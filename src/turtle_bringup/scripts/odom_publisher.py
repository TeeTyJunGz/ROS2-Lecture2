#!/usr/bin/python3

from turtle_bringup.dummy_module import dummy_function, dummy_var

import rclpy
import numpy as np
import math

from rclpy.node import Node
from tf2_ros import TransformBroadcaster
from tf_transformations import quaternion_from_euler

from geometry_msgs.msg import Twist, Point, TransformStamped, PoseStamped
from nav_msgs.msg import Odometry
from turtlesim.msg import Pose

from turtlesim.srv import Spawn
from turtlesim_plus_interfaces.srv import GivePosition
from std_srvs.srv import Empty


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
        # # print(msg)
        # self.turtle1_pose[0] = msg.x
        # self.turtle1_pose[1] = msg.y
        # self.turtle1_pose[2] = msg.theta
        
        # odom_msg = Odometry()
        # t = TransformStamped()
        
        # odom_msg.header.stamp = self.get_clock().now().to_msg()
        # t.header.stamp = self.get_clock().now().to_msg()
        
        # odom_msg.header.frame_id = 'odom'
        # t.header.frame_id = 'odom1'
        
        # odom_msg.child_frame_id = 'turtle1'
        # t.child_frame_id = 'turtle1'
        
        # odom_msg.pose.pose.position.x = self.turtle1_pose[0] - 5.0
        # t.transform.translation.x = self.turtle1_pose[0] - 5.0
        
        # odom_msg.pose.pose.position.y = self.turtle1_pose[1] - 5.0
        # t.transform.translation.y = self.turtle1_pose[1] - 5.0
        
        # q = quaternion_from_euler(0, 0, self.turtle1_pose[2])
        
        # odom_msg.pose.pose.orientation.x = q[0] - 5.0
        # t.transform.rotation.x = q[0] - 10.0
        # odom_msg.pose.pose.orientation.y = q[1] - 5.0
        # t.transform.rotation.y = q[1] - 10.0
        # odom_msg.pose.pose.orientation.z = q[2] - 5.0
        # t.transform.rotation.z = q[2] - 10.0
        # odom_msg.pose.pose.orientation.w = q[3] - 5.0
        # t.transform.rotation.w = q[3] - 10.0
        
        # self.odom1_pub.publish(odom_msg)
        # self.tf_broadcaster.sendTransform(t)
        self.Odom_pub(msg, 'odom1', 'turtle1')        

    def turtle2_callback(self, msg):
        # self.turtle2_pose[0] = msg.x
        # self.turtle2_pose[1] = msg.y
        # self.turtle2_pose[2] = msg.theta  
              
        # odom_msg = Odometry()
        # t = TransformStamped()
        
        # odom_msg.header.stamp = self.get_clock().now().to_msg()
        # t.header.stamp = self.get_clock().now().to_msg()
        
        # odom_msg.header.frame_id = 'odom'
        # t.header.frame_id = 'odom2'
        
        # odom_msg.child_frame_id = 'turtle2'
        # t.child_frame_id = 'turtle2'
         
        # odom_msg.pose.pose.position.x = self.turtle2_pose[0]
        # t.transform.translation.x = self.turtle2_pose[0]
        
        # odom_msg.pose.pose.position.y = self.turtle2_pose[1]
        # t.transform.translation.y = self.turtle2_pose[1]
        
        # q = quaternion_from_euler(0, 0, self.turtle2_pose[2])
        
        # odom_msg.pose.pose.orientation.x = q[0]
        # t.transform.rotation.x = q[0]
        # odom_msg.pose.pose.orientation.y = q[1]
        # t.transform.rotation.y = q[1]
        # odom_msg.pose.pose.orientation.z = q[2]
        # t.transform.rotation.z = q[2]
        # odom_msg.pose.pose.orientation.w = q[3]
        # t.transform.rotation.w = q[3]
        
        # # self.Odom_pub()
        # self.odom2_pub.publish(odom_msg)
        # self.tf_broadcaster.sendTransform(t)
        self.Odom_pub(msg, 'odom2', 'turtle2')        

    
    def Odom_pub(self, msg, turtle_name, child_frame_id):
        odom_msg = Odometry()
        t = TransformStamped()
        
        # Get current time for timestamps
        current_time = self.get_clock().now().to_msg()
        
        # Set up header information for odometry and transform
        odom_msg.header.stamp = current_time
        odom_msg.header.frame_id = 'odom'  # Common odometry frame for both turtles
        t.header.stamp = current_time
        t.header.frame_id = 'odom'  # Set parent frame as 'odom' for both turtles
        
        # Child frame ID for both messages
        odom_msg.child_frame_id = child_frame_id
        t.child_frame_id = child_frame_id
        
        # Position from the turtle's pose message
        odom_msg.pose.pose.position.x = msg.x
        odom_msg.pose.pose.position.y = msg.y
        t.transform.translation.x = msg.x
        t.transform.translation.y = msg.y
        
        # Convert the turtle's theta to a quaternion for the odometry and transform messages
        q = quaternion_from_euler(0, 0, msg.theta)
        odom_msg.pose.pose.orientation.x = q[0]
        odom_msg.pose.pose.orientation.y = q[1]
        odom_msg.pose.pose.orientation.z = q[2]
        odom_msg.pose.pose.orientation.w = q[3]
        t.transform.rotation.x = q[0]
        t.transform.rotation.y = q[1]
        t.transform.rotation.z = q[2]
        t.transform.rotation.w = q[3]
        
        # Publish the odometry message and the transform
        if turtle_name == 'odom1':
            self.odom1_pub.publish(odom_msg)
        else:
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
