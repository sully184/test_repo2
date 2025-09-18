#!/usr/bin/env python3
import rclpy, time, math
from rclpy.node import Node
from geometry_msgs.msg import Twist as TwistMsg
from nav_msgs.msg import Odometry
from std_msgs.msg import Int16MultiArray
from sensor_msgs.msg import BatteryState

class ArduinoEmulator(Node):
	def __init__(self):
		super().__init__('arduino_emulator')
		self.wheel_base = 0.25   #what's wheel base?
		self.max_pwm = 255
		
		self.sub = self.create_subscription(TwistMsg, '/cmd_vel', self.cmd_cb, 10)
		self.odom_pub = self.create_publisher(Odometry, 'odom', 10)
		self.pwm_pub = self.create_publisher(Int16MultiArray, 'motor_pwm', 10)
		self.battery_pub = self.create_publisher(BatteryState, 'battery_state', 10)
		
		self.x = 0.0; self.y = 0.0; self.yaw = 0.0
		self.desired_v = 0.0; self.desired_w = 0.0
		self.last_t = time.time()
		self.create_timer(0.05, self.timer_cb)  #20 Hz

	
	def cmd_cb(self, msg: TwistMsg):
		self.desired_v = msg.linear.x
		self.desired_w = msg.angular.z
		
		#differential drive wheel speeds (m/s)
		velocity_l = self.desired_v - (self.desired_w * self.wheel_base / 2.0)	
		velocity_r = self.desired_v + (self.desired_w * self.wheel_base / 2.0)

		#map speed -> fake pwm //very simple linear mapping
		pwm_l = int(max(-self.max_pwm, min(self.max_pwm, velocity_l * 100)))	
		pwm_r = int(max(-self.max_pwm, min(self.max_pwm, velocity_r * 100)))

		arr = Int16MultiArray()
		arr.data = [pwm_l, pwm_r]
		self.pwm_pub.publish(arr)
		self.get_logger().info(f'cmd_vel v={self.desired_v:.2f} w={self.desired_w:.2f} -> pwm {arr.data}')	
		

	def timer_cb(self):
		t = time.time()
		dt = t - self.last_t; self_last_t = t
		
		#simple kinematic integration
		self.x += self.desired_v * math.cos(self.yaw) * dt
		self.y += self.desired_v * math.sin(self.yaw) * dt
		self.yaw += self.desired_w * dt
		
		odom = Odometry()
		odom.header.stamp = self.get_clock().now().to_msg()
		odom.header.frame_id = 'odom'
		odom.child_frame_id = 'base_link'
		odom.pose.pose.position.x = self.x 		
		odom.pose.pose.position.y = self.y

		#quarternion for yaw only
		odom.pose.pose.orientation.z = math.sin(self.yaw / 2.0) 		
		odom.pose.pose.orientation.w = math.cos(self.yaw / 2.0) 		
		odom.twist.twist.linear.x = self.desired_v 		
		odom.twist.twist.angular.z = self.desired_w 		
		self.odom_pub.publish(odom)

		#publish simple battery state
		battery = BatteryState()
		battery.voltage = 12.0
		battery.percentage = 0.95
		self.battery_pub.publish(battery)


def main(args=None):
	print('Initializing ...')
	rclpy.init(args=args)
	node = ArduinoEmulator()
	rclpy.spin(node)
	node.destroy_node()
	print('Shutting down ...')
	rclpy.shutdown()
	
if __name__ == '__main__':
	main()
