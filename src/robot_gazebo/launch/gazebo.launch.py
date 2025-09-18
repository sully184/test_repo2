from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
	pkg_gazebo = get_package_share_directory('gazebo_ros');
	pkg_my_robot = get_package_share_directory('robot_gazebo');

	#world and robot paths
	default_world = os.path.join(pkg_my_robot, 'worlds', 'maze.sdf')
	urdf = os.path.join(pkg_my_robot, 'urdf', 'robot_gazebo.urdf.xacro')
	
	world = LaunchConfiguration('world')

	return LaunchDescription([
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
		Node(
			package='gazebo_ros',
			executable='spawn_entity.py',
			#arguments={'-entity', 'my_robot', '-topic', 'robot_description'},
			arguments={'-entity', 'my_robot', '-file', Command(['xacro ', urdf])},
			output='screen'
		),

		#publish tf from urdf	
		Node(
			package="robot_state_publisher",
			executable="robot_state_publisher",
			name="robot_state_publisher",
			output="screen",
			parameters=[{"robot_description": Command(['xacro ', urdf])}],
			arguments=["src/robot_description/urdf/robot_df.urdf"]
		), 
		
		#launch RViz
		Node(
			package='rviz2',
			executable='rviz2',
			name='rviz2',
			output='screen'
		)	
	])
