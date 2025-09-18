from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess, RegisterEventHandler, SetEnvironmentVariable, TimerAction

from launch.event_handlers import OnProcessStart, OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command

from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
	pkg_gazebo = get_package_share_directory('gazebo_ros');
	pkg_my_robot = get_package_share_directory('robot_description');

	#world and robot paths
	default_world = os.path.join(pkg_my_robot, 'worlds', 'cones.sdf')
	urdf = os.path.join(pkg_my_robot, 'urdf', 'robot.urdf.xacro')
	urdf_file = os.path.join(pkg_my_robot, 'urdf', 'robot.urdf')
	controller_file = os.path.join(pkg_my_robot, 'config', 'controller.yaml')
	gazebo_params = os.path.join(pkg_my_robot, 'config', 'gazebo_params.yaml')
	
	world = LaunchConfiguration('world')

	#gazebo = ExecuteProcess(cmd=['gazebo', '--verbose', default_world, '-s', 'libgazebo_ros_factory.so']							,output='screen')

	rviz = Node(
			package='rviz2',
			executable='rviz2',
			name='rviz2',
			output='screen'
		)

	rsp = Node(
			package="robot_state_publisher",
			executable="robot_state_publisher",
			name="robot_state_publisher",
			output="screen",
			arguments=["src/robot_description/urdf/robot.urdf"]
		) 
	
	jsp = Node(
			package="joint_state_publisher_gui",
			executable="joint_state_publisher_gui",
			name="joint_state_publisher_gui",
			output="screen"
		)

	spawn_robot = Node(
					package='gazebo_ros',
					executable='spawn_entity.py',
					arguments=['-entity', 'my_robot', '-topic', "robot_description"],
					output='screen'
					)

	delayed_spawn = TimerAction(period=15.0, actions=[spawn_robot])
	
	control_mng = Node(
					package='controller_manager',
					executable='ros2_control_node',
					parameters=[os.path.join(pkg_my_robot, 'config', 'controller.yaml')],
					remappings=[('~/robot_description','/robot_description')],
					output='screen'
					)

	load_joint_state_controller = ExecuteProcess(
									cmd=[
										'ros2', 'control', 'load_controller',
										'--set-state', 'active', 'joint_state_broadcaster'
									],
									output='screen'
								)

	load_diff_drive_controller = ExecuteProcess(
									cmd=[
										'ros2', 'control', 'load_controller',
										'--set-state', 'active', 'diff_drive_controller'
									],
									output='screen'
								)
	delayed_load = TimerAction(period=30.0, actions=[load_joint_state_controller, load_diff_drive_controller])

	return LaunchDescription([
		#publish tf from urdf	
		rsp,

		#launch RViz
		#rviz,

        #world arg
		DeclareLaunchArgument(
			'world',
			default_value=default_world,
			description='SDF World File'
		),

		#launch gazebo
		IncludeLaunchDescription(
			PythonLaunchDescriptionSource(os.path.join(pkg_gazebo, 'launch', 'gazebo.launch.py')),
			launch_arguments={
				'world': world,
				'extra_gazebo_args': '--ros-args --params-file' + gazebo_params
			}.items()
		),

		#spawn robot in gazebo
		delayed_spawn,

		#control_mng,

		#delayed_load
	])

