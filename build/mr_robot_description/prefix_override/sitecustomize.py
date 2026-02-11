import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/shivam/ros2_ws/src/mr_robot_description/install/mr_robot_description'
