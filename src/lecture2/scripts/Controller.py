#!/usr/bin/python3

from lecture2.dummy_module import dummy_function, dummy_var

import rclpy
import numpy as np

from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from tf_transformations import quaternion_from_euler

from geometry_msgs.msg import Twist, Point, TransformStamped
from nav_msgs.msg import Odometry
from turtlesim.msg import Pose

from turtlesim_plus_interfaces.srv import GivePosition
from std_srvs.srv import Empty

class DummyNode(Node):
    def __init__(self):
        super().__init__('Controller_Node')
        
        self.tf_broadcaster = TransformBroadcaster(self)
        
        self.cmd_vel_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle_callback, 10)
        self.mouse_sub = self.create_subscription(Point, '/mouse_position', self.mouse_callback, 10)
        
        # self.pizza_client = self.create_client(GivePosition, 'spawn_pizza')
        # self.eaten_client = self.create_client(Empty, '/turtle1/eat')

        self.create_timer(0.1, self.timer_callback)

        self.turtle_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta
        self.mouse_pose = np.array([0.0, 0.0]) #x, y

    def cmd_vel(self, v, w):
        msg = Twist()
        msg.linear.x = v
        msg.angular.z = w
        self.cmd_vel_pub.publish(msg)

    def turtle_callback(self, msg):
        # print(msg)
        self.turtle_pose[0] = msg.x
        self.turtle_pose[1] = msg.y
        self.turtle_pose[2] = msg.theta
        
        odom_msg = Odometry()
        t = TransformStamped()
        
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        t.header.stamp = self.get_clock().now().to_msg()
        
        odom_msg.header.frame_id = 'odom'
        t.header.frame_id = 'odom'
        
        odom_msg.child_frame_id = 'turtle'
        t.child_frame_id = 'turtle'
        
        odom_msg.pose.pose.position.x = self.turtle_pose[0]
        t.transform.translation.x = self.turtle_pose[0]
        
        odom_msg.pose.pose.position.y = self.turtle_pose[1]
        t.transform.translation.y = self.turtle_pose[1]
        
        q = quaternion_from_euler(0, 0, self.turtle_pose[2])
        
        odom_msg.pose.pose.orientation.x = q[0]
        t.transform.rotation.x = q[0]
        odom_msg.pose.pose.orientation.y = q[1]
        t.transform.rotation.y = q[1]
        odom_msg.pose.pose.orientation.z = q[2]
        t.transform.rotation.z = q[2]
        odom_msg.pose.pose.orientation.w = q[3]
        t.transform.rotation.w = q[3]
        
        self.odom_pub.publish(odom_msg)
        self.tf_broadcaster.sendTransform(t)
                # print(self.turtle_pose)

    def mouse_callback(self, msg):
        self.mouse_pose[0] = msg.x
        self.mouse_pose[1] = msg.y

        # self.give_pizza(self.mouse_pose)
        # print(self.mouse_pose)

    # def give_pizza(self, pos):
    #     pos_req = GivePosition.Request()
    #     pos_req.x = pos[0]
    #     pos_req.y = pos[1]
    #     print(pos_req)
    #     self.pizza_client.call_async(pos_req)

    # def eat_pizza(self):
    #     self.eaten_client.call_async(Empty.Request())
    
    def timer_callback(self):
        dx = self.mouse_pose[0] - self.turtle_pose[1]
        dy = self.mouse_pose[0] - self.turtle_pose[1]

        print(dx)
        print(dy)
        self.cmd_vel(0.0,0.0)
        # self.eat_pizza()
        #  print(self.turtle_pose)

def main(args=None):
    rclpy.init(args=args)
    node = DummyNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__':
    main()
