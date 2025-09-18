from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess, RegisterEventHandler, SetEnvironmentVariable
from launch.event_handlers import OnProcessStart
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
	pkg_share = get_package_share_directory('robot_description')
	
	#paths
	world_file = os.path.join(pkg_share, 'worlds', 'cones.sdf')
	urdf = os.path.join(pkg_share, 'urdf', 'robot.urdf.xacro')
	urdf_file = os.path.join(pkg_share, 'urdf', 'robot.urdf')
	bridge_config = os.path.join(pkg_share, 'config', 'bridge_config.yaml')
	controller_config = os.path.join(pkg_share, 'config', 'controller.yaml')

	#start ignition
	gazebo = ExecuteProcess(cmd=['gazebo', '--verbose', 'empty.world', '-s', 'libgazebo_ros_factory.so']							,output='screen')
	#ign_gazebo = ExecuteProcess(
	#				cmd=['ign', 'gazebo', '-s'],
	#				output='screen'
	#			)

	#robot state publisher
	rsp = Node(
			package="robot_state_publisher",
			executable="robot_state_publisher",
			name="robot_state_publisher",
			output="screen",
			#parameters=[{"robot_description": Command(['xacro ', urdf])}],
			#parameters=[{"robot_description": urdf_file}],
			arguments=["src/robot_description/urdf/robot.urdf"]
			#arguments=["urdf_file"]
		) 

	#joint_state_publisher
	jsp = Node(
			package="joint_state_publisher_gui",
			executable="joint_state_publisher_gui",
			name="joint_state_publisher_gui",
			output="screen"
		)

	#rviz
	rviz_start = Node(
					package='rviz2',
					executable='rviz2',
					name='rviz2',
					output='screen'
				)

	#spawn robot
	spawn_robot = Node(
					package='ros_gz_sim',
					executable='create',
					arguments=['-name', 'my_robot', '-file', urdf_file],
					output='screen'
				)
	
	spawn_robot2 = Node(
					package='gazebo_ros',
					executable='spawn_entity.py',
					arguments=['-entity', 'my_robot', '-topic', "robot_description"],
					output='screen'
					)

	#start ros_ign_bridge with config
	bridge = Node(
				package='gazebo_ros_bridge',
				executable='parameter_bridge',
				arguments=['--ros-args', '--params-file', bridge_config],
				output='screen'
				)

	#start ros2_control
	control_node = Node(
					package='controller_manager',
					executable='ros2_control_node',
					parameters=[
						#os.path.join(pkg_my_robot, 'urdf', 'robot.urdf'), 
						#{"robot_description": open(urdf_file).read()},
						#urdf_file,
						controller_config
						#{"robot_description": controller_file}
						#os.path.join(pkg_my_robot, 'config', 'controller.yaml')
						],
					output='screen'
				)

	#auto load controllers after control node starts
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

	#delay loading until ros2_control_node is running
	controllers_loader = RegisterEventHandler(
								event_handler=OnProcessStart(
								target_action=control_node,
								on_start=[load_joint_state_controller, load_diff_drive_controller]
							)
						)

	#teleop
	teleop = Node(
				package='teleop_twist_keyboard',
				executable='teleop_twist_keyboard',
				name='teleop',
				output='screen',
				prefix='xterm -e',
				remappings=[('/diff_drive_controller', '/cmd_vel_unstamped')]  #ensure it publishes to bridged topic
			)
	
	return LaunchDescription([
        SetEnvironmentVariable('LIBGL_ALWAYS_SOFTWARE', '1'),
		SetEnvironmentVariable('MESA_GL_VERSION_OVERRIDE', '3.3'),
		SetEnvironmentVariable('MESA_GLSL_VERSION_OVERRIDE', '330'),
		SetEnvironmentVariable('IGN_RENDERING_ENGINE_PATH', '/usr/lib/x86_64-linux-gnu/ign-rendering-6/engine-plugins'),
		SetEnvironmentVariable('IGN_RENDERING_ENGINE', 'ogre2'),
		SetEnvironmentVariable('DISPLAY', ':0'),
		SetEnvironmentVariable('QT_X11_NO_MITSHM', '1'),

		gazebo, 
		rsp,
		rviz_start,
		spawn_robot2,
		#bridge,
		control_node,
		controllers_loader,
		#teleop,
	]) 
	
