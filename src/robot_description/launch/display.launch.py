from launch import LaunchDescription
from launch_ros.actions import Node
import os

def generate_launch_description():
	urdf_file = os.path.join(os.path.dirname(__file__), '..', 'urdf', 'robot.urdf')
	with open(urdf_file, 'r') as infp:
		robot_desc = infp.read()

	return LaunchDescription([
			Node(
				package="rviz2",
				executable="rviz2",
				name="rviz2",
				output="screen",
			), 
			Node(
				package="robot_state_publisher",
				executable="robot_state_publisher",
				name="robot_state_publisher",
				output="screen",
				parameters=[{"robot_description": robot_desc}],
				#arguments=["src/robot_description/urdf/robot_df.urdf"]
			), 
			Node(
				package="joint_state_publisher_gui",
				executable="joint_state_publisher_gui",
				name="joint_state_publisher_gui",
				output="screen"
			)
])
