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
	
	world = LaunchConfiguration('world')

	#gazebo = ExecuteProcess(cmd=['gazebo', '--verbose', 'empty.world', 'libgazebo_ros_factory.so']							,output='screen')
	gazebo = ExecuteProcess(cmd=['gazebo', '--verbose', default_world, '-s', 'libgazebo_ros_factory.so']							,output='screen')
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
			#parameters=[{"robot_description": Command(['xacro ', urdf])}],
			#parameters=[{"robot_description": urdf_file}],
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

	delayed_spawn = TimerAction(period=50.0, actions=[spawn_robot])

	spawn_after_gazebo = RegisterEventHandler(
							event_handler=OnProcessStart(target_action=gazebo, on_start=[spawn_robot])
						)

	control_mng = Node(
					package='controller_manager',
					executable='ros2_control_node',
					parameters=[
						os.path.join(pkg_my_robot, 'urdf', 'robot.urdf'), 
						#{"robot_description": urdf_file},
						#{"robot_description": controller_file}
						os.path.join(pkg_my_robot, 'config', 'controller.yaml')
					],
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
	
	return LaunchDescription([
        SetEnvironmentVariable('LIBGL_ALWAYS_SOFTWARE', '1'),
		SetEnvironmentVariable('MESA_GL_VERSION_OVERRIDE', '3.3'),
		SetEnvironmentVariable('MESA_GLSL_VERSION_OVERRIDE', '330'),
		SetEnvironmentVariable('IGN_RENDERING_ENGINE_PATH', '/usr/lib/x86_64-linux-gnu/ign-rendering-6/engine-plugins'),
		SetEnvironmentVariable('IGN_RENDERING_ENGINE', 'ogre2'),
		SetEnvironmentVariable('DISPLAY', ':0'),
		SetEnvironmentVariable('QT_X11_NO_MITSHM', '1'),

		#gazebo,
		
		#publish tf from urdf	
		rsp,

		#joint state publisher
		#jsp	

		#launch RViz
		rviz,

		#controller manager
		#control_mng,
	
        #world arg
		DeclareLaunchArgument(
			'world',
			default_value=default_world,
			description='SDF World File'
		),

		#launch gazebo
		IncludeLaunchDescription(
			PythonLaunchDescriptionSource(os.path.join(pkg_gazebo, 'launch', 'gazebo.launch.py')),
			launch_arguments={'world': world}.items()
		),


		#spawn robot in gazebo
		#spawn_after_gazebo,
		#spawn_robot,
		delayed_spawn,

		#spawn cones in gazebo
		Node(
			package='gazebo_ros',
			executable='spawn_entity.py',
			#arguments=['-entity', 'my_robot', '-topic', pkg_my_robot],
			arguments=['-entity', 'cones', '-file', default_world],
			#arguments=['-entity', 'my_robot', '-file', urdf_file],
			output='screen'
		),

		#RegisterEventHandler(
		#	event_handler=OnProcessExit(
		#		target_action=spawn_after_gazebo,
		#		on_exit=[load_joint_state_controller, load_diff_drive_controller]
		#	)
		#)
		
		#RegisterEventHandler(
		#	event_handler=OnProcessExit(
		#		target_action=load_joint_state_controller,
		#		on_exit=[load_diff_drive_controller]
		#	)
		#)
	])
