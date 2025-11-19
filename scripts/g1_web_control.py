#!/usr/bin/env python3
"""
Simple web interface for G1 arm control in Gazebo
Runs on port 5002 (separate from Minilift on 5001)
"""

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from sensor_msgs.msg import JointState
from builtin_interfaces.msg import Duration
from flask import Flask, render_template_string, jsonify, request
from threading import Thread
import json

class G1WebController(Node):
    def __init__(self):
        super().__init__('g1_web_controller')
        
        # Publishers for arm controllers
        self.left_arm_pub = self.create_publisher(
            JointTrajectory,
            '/g1/left_arm_controller/joint_trajectory',
            10
        )
        
        self.right_arm_pub = self.create_publisher(
            JointTrajectory,
            '/g1/right_arm_controller/joint_trajectory',
            10
        )
        
        self.waist_pub = self.create_publisher(
            JointTrajectory,
            '/g1/waist_controller/joint_trajectory',
            10
        )
        
        # Subscribe to joint states
        self.joint_states = {}
        self.create_subscription(
            JointState,
            '/g1/joint_states',
            self.joint_state_callback,
            10
        )
        
        self.get_logger().info('G1 Web Controller initialized on port 5002')
    
    def joint_state_callback(self, msg):
        """Store latest joint states"""
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.joint_states[name] = {
                    'position': msg.position[i],
                    'velocity': msg.velocity[i] if i < len(msg.velocity) else 0.0
                }
    
    def send_arm_command(self, arm='left', positions=None, duration_sec=2.0):
        """Send trajectory command to arm"""
        if positions is None or len(positions) != 7:
            self.get_logger().error(f'Invalid positions: {positions}')
            return False
        
        msg = JointTrajectory()
        
        if arm == 'left':
            msg.joint_names = [
                'left_shoulder_pitch_joint',
                'left_shoulder_roll_joint',
                'left_shoulder_yaw_joint',
                'left_elbow_joint',
                'left_wrist_roll_joint',
                'left_wrist_pitch_joint',
                'left_wrist_yaw_joint'
            ]
            publisher = self.left_arm_pub
        elif arm == 'right':
            msg.joint_names = [
                'right_shoulder_pitch_joint',
                'right_shoulder_roll_joint',
                'right_shoulder_yaw_joint',
                'right_elbow_joint',
                'right_wrist_roll_joint',
                'right_wrist_pitch_joint',
                'right_wrist_yaw_joint'
            ]
            publisher = self.right_arm_pub
        else:
            self.get_logger().error(f'Invalid arm: {arm}')
            return False
        
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=int(duration_sec), nanosec=int((duration_sec % 1) * 1e9))
        
        msg.points = [point]
        publisher.publish(msg)
        self.get_logger().info(f'Sent command to {arm} arm')
        return True
    
    def send_waist_command(self, positions=None, duration_sec=2.0):
        """Send trajectory command to waist"""
        if positions is None or len(positions) != 3:
            self.get_logger().error(f'Invalid waist positions: {positions}')
            return False
        
        msg = JointTrajectory()
        msg.joint_names = ['waist_yaw_joint', 'waist_roll_joint', 'waist_pitch_joint']
        
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=int(duration_sec), nanosec=int((duration_sec % 1) * 1e9))
        
        msg.points = [point]
        self.waist_pub.publish(msg)
        self.get_logger().info('Sent command to waist')
        return True

# Flask web app
app = Flask(__name__)
g1_controller = None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>G1 Humanoid Control</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .header {
            text-align: center;
            padding: 20px;
            background: rgba(0,0,0,0.3);
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .control-panel {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .control-section {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 10px;
            backdrop-filter: blur(10px);
        }
        .control-section h2 {
            margin-top: 0;
            border-bottom: 2px solid rgba(255,255,255,0.3);
            padding-bottom: 10px;
        }
        button {
            width: 100%;
            padding: 15px;
            margin: 5px 0;
            font-size: 16px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            transition: transform 0.2s;
        }
        button:hover {
            transform: scale(1.05);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }
        button:active {
            transform: scale(0.95);
        }
        .status {
            background: rgba(0,0,0,0.3);
            padding: 10px;
            border-radius: 5px;
            margin-top: 10px;
            font-family: monospace;
            font-size: 12px;
        }
        .emergency {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            font-weight: bold;
            font-size: 18px;
        }
        .info-box {
            background: rgba(0,0,0,0.2);
            padding: 15px;
            border-radius: 5px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🤖 Unitree G1 Humanoid Control</h1>
        <p>Web Interface - Port 5002</p>
    </div>
    
    <div class="control-panel">
        <div class="control-section">
            <h2>Left Arm</h2>
            <button onclick="sendCommand('left', 'raise')">⬆️ Raise Arm</button>
            <button onclick="sendCommand('left', 'lower')">⬇️ Lower Arm</button>
            <button onclick="sendCommand('left', 'wave')">👋 Wave</button>
            <button onclick="sendCommand('left', 'home')">🏠 Home Position</button>
        </div>
        
        <div class="control-section">
            <h2>Right Arm</h2>
            <button onclick="sendCommand('right', 'raise')">⬆️ Raise Arm</button>
            <button onclick="sendCommand('right', 'lower')">⬇️ Lower Arm</button>
            <button onclick="sendCommand('right', 'wave')">👋 Wave</button>
            <button onclick="sendCommand('right', 'home')">🏠 Home Position</button>
        </div>
        
        <div class="control-section">
            <h2>Both Arms</h2>
            <button onclick="sendCommand('both', 'raise')">⬆️ Raise Both</button>
            <button onclick="sendCommand('both', 'lower')">⬇️ Lower Both</button>
            <button onclick="sendCommand('both', 'home')">🏠 Home Position</button>
        </div>
        
        <div class="control-section">
            <h2>Waist Control</h2>
            <button onclick="sendWaistCommand('left')">↪️ Turn Left</button>
            <button onclick="sendWaistCommand('right')">↩️ Turn Right</button>
            <button onclick="sendWaistCommand('home')">🏠 Center</button>
        </div>
    </div>
    
    <div class="info-box">
        <h3>Status</h3>
        <div class="status" id="status">Ready</div>
    </div>
    
    <div class="info-box">
        <h3>ℹ️ Information</h3>
        <p><strong>Minilift Control:</strong> <a href="http://localhost:5001" style="color: #ffd700;">http://localhost:5001</a></p>
        <p><strong>G1 Control:</strong> <a href="http://localhost:5002" style="color: #ffd700;">http://localhost:5002</a> (this page)</p>
        <p><strong>Controllers:</strong> Arms, Waist, and Legs are controlled via ros2_control</p>
    </div>
    
    <script>
        function updateStatus(message) {
            document.getElementById('status').textContent = message;
        }
        
        function sendCommand(arm, action) {
            updateStatus(`Sending ${action} command to ${arm} arm...`);
            
            fetch('/command', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({arm: arm, action: action})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateStatus(`✓ ${action} command sent to ${arm} arm`);
                } else {
                    updateStatus(`✗ Error: ${data.error}`);
                }
            })
            .catch(error => {
                updateStatus(`✗ Network error: ${error}`);
            });
        }
        
        function sendWaistCommand(action) {
            updateStatus(`Sending waist ${action} command...`);
            
            fetch('/waist', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({action: action})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateStatus(`✓ Waist ${action} command sent`);
                } else {
                    updateStatus(`✗ Error: ${data.error}`);
                }
            })
            .catch(error => {
                updateStatus(`✗ Network error: ${error}`);
            });
        }
        
        // Update status every 5 seconds
        setInterval(() => {
            fetch('/status')
                .then(response => response.json())
                .then(data => {
                    // Could display joint states here
                });
        }, 5000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/command', methods=['POST'])
def command():
    global g1_controller
    data = request.json
    arm = data.get('arm', 'left')
    action = data.get('action', 'home')
    
    # Predefined positions for common actions
    positions = {
        'raise': [-1.5, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0],
        'lower': [0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        'wave': [-1.2, 0.5, 0.0, 0.5, 0.0, 0.0, 0.0],
        'home': [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    }
    
    if action not in positions:
        return jsonify({'success': False, 'error': f'Unknown action: {action}'})
    
    try:
        if arm == 'both':
            g1_controller.send_arm_command('left', positions[action])
            g1_controller.send_arm_command('right', positions[action])
        else:
            g1_controller.send_arm_command(arm, positions[action])
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/waist', methods=['POST'])
def waist():
    global g1_controller
    data = request.json
    action = data.get('action', 'home')
    
    positions = {
        'left': [0.5, 0.0, 0.0],
        'right': [-0.5, 0.0, 0.0],
        'home': [0.0, 0.0, 0.0]
    }
    
    if action not in positions:
        return jsonify({'success': False, 'error': f'Unknown action: {action}'})
    
    try:
        g1_controller.send_waist_command(positions[action])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/status')
def status():
    global g1_controller
    return jsonify({
        'joint_states': g1_controller.joint_states if g1_controller else {}
    })

def run_flask():
    app.run(host='0.0.0.0', port=5002, debug=False, use_reloader=False)

def main(args=None):
    global g1_controller
    
    rclpy.init(args=args)
    g1_controller = G1WebController()
    
    # Start Flask in a separate thread
    flask_thread = Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    print("\n" + "="*60)
    print("🤖 G1 Web Control Interface Started")
    print("="*60)
    print(f"🌐 Web Interface: http://localhost:5002")
    print(f"🎮 Minilift Interface: http://localhost:5001")
    print("="*60 + "\n")
    
    try:
        rclpy.spin(g1_controller)
    except KeyboardInterrupt:
        pass
    
    g1_controller.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
