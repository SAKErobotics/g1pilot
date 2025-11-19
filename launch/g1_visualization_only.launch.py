#!/usr/bin/env python3
"""
Simple G1 visualization launch file for RViz only (no real robot needed)
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Get package directory
    pkg_share = get_package_share_directory('g1pilot')
    
    # URDF file
    urdf_file = os.path.join(pkg_share, 'description_files/urdf/29dof.urdf')
    
    # RViz config file
    rviz_config_file = os.path.join(pkg_share, 'config/29dof.rviz')
    
    # Read URDF
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_desc,
            'use_sim_time': use_sim_time
        }]
    )
    
    # Joint state publisher (for manual control in RViz)
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen'
    )
    
    # RViz
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file] if os.path.exists(rviz_config_file) else []
    )
    
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time'
        ),
        
        robot_state_publisher,
        joint_state_publisher_gui,
        rviz,
    ])
