import os
import sys
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro
from launch.actions import DeclareLaunchArgument

from os.path import join

def generate_launch_description():

    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    pkg_ros_gz_rbot = get_package_share_directory('mr_robot_description')


    for arg in sys.argv:
        if arg.startswith("world:="):
            world_name = arg.split(":=")[1]

    
    world_path=get_package_share_directory("mr_robot_description")+"/actors/human_actors.sdf"

    # gz_sim = IncludeLaunchDescription(
    #             PythonLaunchDescriptionSource(
    #                 os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
    #             ),
    #             launch_arguments={
    #                 'gz_args' : world_path + " -v -r"
    #             }.items()          
    #         )

    gazebo=IncludeLaunchDescription(
        PythonLaunchDescriptionSource([get_package_share_directory('ros_gz_sim'), '/launch/gz_sim.launch.py']),launch_arguments={
                    'gz_args' : world_path + " -v 4"
                }.items())

    robot_description_file = os.path.join(pkg_ros_gz_rbot, 'urdf', 'mr_robot.xacro')
    ros_gz_bridge_config = os.path.join(pkg_ros_gz_rbot, 'config', 'ros_gz_bridge_gazebo.yaml')
    
    robot_description_config = xacro.process_file(robot_description_file)
    robot_description = {'robot_description': robot_description_config.toxml()}

   
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[robot_description],
    )
    world_path=get_package_share_directory("mr_robot_description")+"actors/human_actors.sdf"


    spawn_robot = TimerAction(
        period=5.0,  
        actions=[Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                "-topic", "/robot_description",
                "-name", "mr_robot",
                "-allow_renaming", "false",  # prevents "_1" duplicate
                "-x", "0.0",
                "-y", "0.0",
                "-z", "0.32",
                "-Y", "0.0"
            ],
            output='screen'
        )]
    )

    ros_gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': ros_gz_bridge_config}],
        output='screen'
    )
    arg_world_name = DeclareLaunchArgument('actors', default_value='human_actors.sdf',
                                            description="Name of the world to launch")
    return LaunchDescription([
        gazebo,
        arg_world_name,
        spawn_robot,
        ros_gz_bridge,
        robot_state_publisher,
    ])
