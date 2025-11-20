#!/usr/bin/env python3
"""
Simple G1 arm control test using Gazebo JointPositionController plugins
Similar to Minilift's approach - direct position commands to joints
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
import sys
import select
import tty
import termios

class G1SimpleController(Node):
    def __init__(self):
        super().__init__('g1_simple_controller')
        
        # Create publishers for each joint
        self.left_arm_pubs = {
            'shoulder_pitch': self.create_publisher(Float64, '/g1/left_shoulder_pitch/command', 10),
            'shoulder_roll': self.create_publisher(Float64, '/g1/left_shoulder_roll/command', 10),
            'shoulder_yaw': self.create_publisher(Float64, '/g1/left_shoulder_yaw/command', 10),
            'elbow': self.create_publisher(Float64, '/g1/left_elbow/command', 10),
            'wrist_roll': self.create_publisher(Float64, '/g1/left_wrist_roll/command', 10),
            'wrist_pitch': self.create_publisher(Float64, '/g1/left_wrist_pitch/command', 10),
            'wrist_yaw': self.create_publisher(Float64, '/g1/left_wrist_yaw/command', 10),
        }
        
        self.right_arm_pubs = {
            'shoulder_pitch': self.create_publisher(Float64, '/g1/right_shoulder_pitch/command', 10),
            'shoulder_roll': self.create_publisher(Float64, '/g1/right_shoulder_roll/command', 10),
            'shoulder_yaw': self.create_publisher(Float64, '/g1/right_shoulder_yaw/command', 10),
            'elbow': self.create_publisher(Float64, '/g1/right_elbow/command', 10),
            'wrist_roll': self.create_publisher(Float64, '/g1/right_wrist_roll/command', 10),
            'wrist_pitch': self.create_publisher(Float64, '/g1/right_wrist_pitch/command', 10),
            'wrist_yaw': self.create_publisher(Float64, '/g1/right_wrist_yaw/command', 10),
        }
        
        self.waist_pubs = {
            'yaw': self.create_publisher(Float64, '/g1/waist_yaw/command', 10),
            'roll': self.create_publisher(Float64, '/g1/waist_roll/command', 10),
            'pitch': self.create_publisher(Float64, '/g1/waist_pitch/command', 10),
        }
        
        self.get_logger().info('G1 Simple Controller initialized')
        self.get_logger().info('Publishing to individual joint topics')
    
    def send_arm_position(self, arm, positions):
        """Send position commands to arm joints"""
        pubs = self.left_arm_pubs if arm == 'left' else self.right_arm_pubs
        
        joint_names = ['shoulder_pitch', 'shoulder_roll', 'shoulder_yaw', 'elbow',
                      'wrist_roll', 'wrist_pitch', 'wrist_yaw']
        
        for i, joint in enumerate(joint_names):
            if i < len(positions):
                msg = Float64()
                msg.data = float(positions[i])
                pubs[joint].publish(msg)
        
        self.get_logger().info(f'Sent {arm} arm positions: {positions}')
    
    def send_waist_position(self, positions):
        """Send position commands to waist joints"""
        joint_names = ['yaw', 'roll', 'pitch']
        
        for i, joint in enumerate(joint_names):
            if i < len(positions):
                msg = Float64()
                msg.data = float(positions[i])
                self.waist_pubs[joint].publish(msg)
        
        self.get_logger().info(f'Sent waist positions: {positions}')
    
    def raise_arms(self):
        """Raise both arms"""
        positions = [-1.5, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0]
        self.send_arm_position('left', positions)
        self.send_arm_position('right', positions)
    
    def lower_arms(self):
        """Lower both arms"""
        positions = [0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.send_arm_position('left', positions)
        self.send_arm_position('right', positions)
    
    def wave_left(self):
        """Wave left arm"""
        positions = [-1.2, 0.5, 0.0, 0.5, 0.0, 0.0, 0.0]
        self.send_arm_position('left', positions)
    
    def wave_right(self):
        """Wave right arm"""
        positions = [-1.2, -0.5, 0.0, 0.5, 0.0, 0.0, 0.0]
        self.send_arm_position('right', positions)
    
    def home_position(self):
        """Return to home position"""
        positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.send_arm_position('left', positions)
        self.send_arm_position('right', positions)
        self.send_waist_position([0.0, 0.0, 0.0])
    
    def turn_waist_left(self):
        """Turn waist left"""
        self.send_waist_position([0.5, 0.0, 0.0])
    
    def turn_waist_right(self):
        """Turn waist right"""
        self.send_waist_position([-0.5, 0.0, 0.0])

def print_menu():
    print("\n" + "="*50)
    print("G1 Simple Control Test")
    print("="*50)
    print("1 - Raise both arms")
    print("2 - Lower both arms")
    print("3 - Wave left arm")
    print("4 - Wave right arm")
    print("5 - Turn waist left")
    print("6 - Turn waist right")
    print("0 - Home position (all zeros)")
    print("q - Quit")
    print("="*50)

def main(args=None):
    rclpy.init(args=args)
    controller = G1SimpleController()
    
    # Set terminal to raw mode for single key input
    old_settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setcbreak(sys.stdin.fileno())
        
        print_menu()
        
        while rclpy.ok():
            # Check if input is available
            if select.select([sys.stdin], [], [], 0.1)[0]:
                key = sys.stdin.read(1)
                
                if key == '1':
                    print("\n>>> Raising arms...")
                    controller.raise_arms()
                elif key == '2':
                    print("\n>>> Lowering arms...")
                    controller.lower_arms()
                elif key == '3':
                    print("\n>>> Waving left arm...")
                    controller.wave_left()
                elif key == '4':
                    print("\n>>> Waving right arm...")
                    controller.wave_right()
                elif key == '5':
                    print("\n>>> Turning waist left...")
                    controller.turn_waist_left()
                elif key == '6':
                    print("\n>>> Turning waist right...")
                    controller.turn_waist_right()
                elif key == '0':
                    print("\n>>> Returning to home position...")
                    controller.home_position()
                elif key == 'q' or key == 'Q':
                    print("\n>>> Quitting...")
                    break
                elif key == 'h' or key == 'H':
                    print_menu()
            
            # Spin once to process callbacks
            rclpy.spin_once(controller, timeout_sec=0.01)
    
    finally:
        # Restore terminal settings
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
