#!/usr/bin/env python3
"""
Simple test script to control G1 arms in Gazebo using ros2_control
"""

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import math

class G1ArmTester(Node):
    def __init__(self):
        super().__init__('g1_arm_tester')
        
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
        
        self.get_logger().info('G1 Arm Tester initialized')
        self.get_logger().info('Commands:')
        self.get_logger().info('  1 - Raise both arms')
        self.get_logger().info('  2 - Lower both arms')
        self.get_logger().info('  3 - Wave left arm')
        self.get_logger().info('  4 - Wave right arm')
        self.get_logger().info('  0 - Return to home position')
    
    def send_arm_command(self, arm='left', positions=None, duration_sec=2.0):
        """Send a trajectory command to an arm"""
        if positions is None:
            positions = [0.0] * 7  # Home position
        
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
        else:  # right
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
        
        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start = Duration(sec=int(duration_sec), nanosec=int((duration_sec % 1) * 1e9))
        
        msg.points = [point]
        
        publisher.publish(msg)
        self.get_logger().info(f'Sent command to {arm} arm')
    
    def raise_arms(self):
        """Raise both arms up"""
        self.get_logger().info('Raising both arms...')
        # Shoulder pitch negative = arms up
        positions = [-1.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.send_arm_command('left', positions)
        self.send_arm_command('right', positions)
    
    def lower_arms(self):
        """Lower both arms down"""
        self.get_logger().info('Lowering both arms...')
        positions = [0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.send_arm_command('left', positions)
        self.send_arm_command('right', positions)
    
    def wave_left(self):
        """Wave left arm"""
        self.get_logger().info('Waving left arm...')
        # Raise arm and move shoulder roll
        positions = [-1.2, 0.5, 0.0, 0.5, 0.0, 0.0, 0.0]
        self.send_arm_command('left', positions, duration_sec=1.0)
    
    def wave_right(self):
        """Wave right arm"""
        self.get_logger().info('Waving right arm...')
        # Raise arm and move shoulder roll
        positions = [-1.2, -0.5, 0.0, 0.5, 0.0, 0.0, 0.0]
        self.send_arm_command('right', positions, duration_sec=1.0)
    
    def home_position(self):
        """Return to home position"""
        self.get_logger().info('Returning to home position...')
        positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.send_arm_command('left', positions)
        self.send_arm_command('right', positions)

def main(args=None):
    rclpy.init(args=args)
    node = G1ArmTester()
    
    print("\n" + "="*60)
    print("G1 Arm Control Test")
    print("="*60)
    print("Commands:")
    print("  1 - Raise both arms")
    print("  2 - Lower both arms")
    print("  3 - Wave left arm")
    print("  4 - Wave right arm")
    print("  0 - Return to home position")
    print("  q - Quit")
    print("="*60 + "\n")
    
    try:
        while rclpy.ok():
            cmd = input("Enter command: ").strip()
            
            if cmd == '1':
                node.raise_arms()
            elif cmd == '2':
                node.lower_arms()
            elif cmd == '3':
                node.wave_left()
            elif cmd == '4':
                node.wave_right()
            elif cmd == '0':
                node.home_position()
            elif cmd == 'q':
                break
            else:
                print("Invalid command")
            
            rclpy.spin_once(node, timeout_sec=0.1)
    
    except KeyboardInterrupt:
        pass
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
