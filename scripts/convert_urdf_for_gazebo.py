#!/usr/bin/env python3
"""
Convert package:// URIs to file:// URIs for Gazebo Harmonic compatibility
"""

import sys
import os
from ament_index_python.packages import get_package_share_directory

def convert_package_uris(urdf_content, package_name):
    """Replace package:// URIs with file:// absolute paths"""
    package_path = get_package_share_directory(package_name)
    
    # Replace package:// with file:// absolute path
    package_uri = f"package://{package_name}/"
    file_uri = f"file://{package_path}/"
    
    converted = urdf_content.replace(package_uri, file_uri)
    return converted

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: convert_urdf_for_gazebo.py <input_urdf> <output_urdf>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    with open(input_file, 'r') as f:
        urdf_content = f.read()
    
    # Convert package URIs
    converted = convert_package_uris(urdf_content, 'g1pilot')
    
    with open(output_file, 'w') as f:
        f.write(converted)
    
    print(f"Converted URDF written to: {output_file}")
