#!/usr/bin/python3

from turtle_bringup.dummy_module import dummy_function, dummy_var

import rclpy
import numpy as np
import math

from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from tf_transformations import quaternion_from_euler

from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from turtlesim.msg import Pose

class odom_publisher(Node):
    def __init__(self):
        super().__init__('odom_publisher_Node')
        
        self.tf_broadcaster = TransformBroadcaster(self)
        
        self.odom1_pub = self.create_publisher(Odometry, '/odom1', 10)
        self.odom2_pub = self.create_publisher(Odometry, '/odom2', 10)
        
        self.pose1_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle1_callback, 10)
        self.pose2_sub = self.create_subscription(Pose, '/turtle2/pose', self.turtle2_callback, 10)

        self.create_timer(0.1, self.timer_callback)

        self.turtle1_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta
        self.turtle2_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta

    def turtle1_callback(self, msg):
        self.Odom_pub(msg, 'odom1', 'turtle1')        

    def turtle2_callback(self, msg):
        self.Odom_pub(msg, 'odom2', 'turtle2')        

    
    def Odom_pub(self, msg, turtle_name, child_frame_id):
        odom_msg = Odometry()
        t = TransformStamped()
        
        current_time = self.get_clock().now().to_msg()
        
        odom_msg.header.stamp = current_time
        odom_msg.header.frame_id = 'odom'
        t.header.stamp = current_time
        t.header.frame_id = 'odom'
        
        odom_msg.child_frame_id = child_frame_id
        t.child_frame_id = child_frame_id
        
        odom_msg.pose.pose.position.x = msg.x - 5.0
        odom_msg.pose.pose.position.y = msg.y - 5.0
        t.transform.translation.x = msg.x - 5.0
        t.transform.translation.y = msg.y - 5.0
        
        q = quaternion_from_euler(0, 0, msg.theta)
        odom_msg.pose.pose.orientation.x = q[0]
        odom_msg.pose.pose.orientation.y = q[1]
        odom_msg.pose.pose.orientation.z = q[2]
        odom_msg.pose.pose.orientation.w = q[3]
        t.transform.rotation.x = q[0]
        t.transform.rotation.y = q[1]
        t.transform.rotation.z = q[2]
        t.transform.rotation.w = q[3]
        
        if turtle_name is 'odom1':
            self.odom1_pub.publish(odom_msg)
        if turtle_name is 'odom2':
            self.odom2_pub.publish(odom_msg)
        
        self.tf_broadcaster.sendTransform(t)
    
    def timer_callback(self):
        pass
        

def main(args=None):
    rclpy.init(args=args)
    node = odom_publisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__':
    main()
