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
        
        # self.cmd_vel_pub = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)
        self.odom1_pub = self.create_publisher(Odometry, '/odom1', 10)
        self.odom2_pub = self.create_publisher(Odometry, '/odom2', 10)
        
        self.pose1_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle1_callback, 10)
        self.pose2_sub = self.create_subscription(Pose, '/turtle2/pose', self.turtle2_callback, 10)
        # self.posePizza_sub = self.create_subscription(Pose, '/crazy_pizza', self.pizza_callback, 10)
        
        # self.mouse_sub = self.create_subscription(Point, '/mouse_position', self.mouse_callback, 10)
        # self.mouseRviz_sub = self.create_subscription(PoseStamped, '/goal_pose', self.mouseRviz_callback, 10)
        
        # self.turtle_client = self.create_client(Spawn, '/spawn_turtle')
        # self.pizza_client = self.create_client(GivePosition, 'spawn_pizza')
        # self.eaten_client = self.create_client(Empty, '/turtle2/eat')

        self.create_timer(0.1, self.timer_callback)

        self.turtle1_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta
        self.turtle2_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta

        self.pizza_pose = np.array([0.0, 0.0])
        self.mouse_pose = np.array([0.0, 0.0]) #x, y
        self.mouseRviz_pose = np.array([0.0, 0.0]) #x, y
        self.pizza_count = 0
        self.turtle_count = 0

    # def cmd_vel(self, v, w):
    #     msg = Twist()
    #     msg.linear.x = v
    #     msg.angular.z = w
    #     self.cmd_vel_pub.publish(msg)

    def turtle1_callback(self, msg):
        # print(msg)
        self.turtle1_pose[0] = msg.x
        self.turtle1_pose[1] = msg.y
        self.turtle1_pose[2] = msg.theta
        odom_msg = Odometry()
        t = TransformStamped()
        
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        t.header.stamp = self.get_clock().now().to_msg()
        
        odom_msg.header.frame_id = 'odom'
        t.header.frame_id = 'odom1'
        
        odom_msg.child_frame_id = 'turtle1'
        t.child_frame_id = 'turtle1'
        
        odom_msg.pose.pose.position.x = self.turtle1_pose[0] - 5.0
        t.transform.translation.x = self.turtle1_pose[0] - 5.0
        
        odom_msg.pose.pose.position.y = self.turtle1_pose[1] - 5.0
        t.transform.translation.y = self.turtle1_pose[1] - 5.0
        
        q = quaternion_from_euler(0, 0, self.turtle1_pose[2])
        
        odom_msg.pose.pose.orientation.x = q[0] - 5.0
        t.transform.rotation.x = q[0] - 10.0
        odom_msg.pose.pose.orientation.y = q[1] - 5.0
        t.transform.rotation.y = q[1] - 10.0
        odom_msg.pose.pose.orientation.z = q[2] - 5.0
        t.transform.rotation.z = q[2] - 10.0
        odom_msg.pose.pose.orientation.w = q[3] - 5.0
        t.transform.rotation.w = q[3] - 10.0
        
        self.odom1_pub.publish(odom_msg)
        self.tf_broadcaster.sendTransform(t)
        
    def turtle2_callback(self, msg):
        # print(msg)
        self.turtle2_pose[0] = msg.x
        self.turtle2_pose[1] = msg.y
        self.turtle2_pose[2] = msg.theta        
        odom_msg = Odometry()
        t = TransformStamped()
        
        odom_msg.header.stamp = self.get_clock().now().to_msg()
        t.header.stamp = self.get_clock().now().to_msg()
        
        odom_msg.header.frame_id = 'odom'
        t.header.frame_id = 'odom2'
        
        odom_msg.child_frame_id = 'turtle2'
        t.child_frame_id = 'turtle2'
         
        odom_msg.pose.pose.position.x = self.turtle2_pose[0]
        t.transform.translation.x = self.turtle2_pose[0]
        
        odom_msg.pose.pose.position.y = self.turtle2_pose[1]
        t.transform.translation.y = self.turtle2_pose[1]
        
        q = quaternion_from_euler(0, 0, self.turtle2_pose[2])
        
        odom_msg.pose.pose.orientation.x = q[0]
        t.transform.rotation.x = q[0]
        odom_msg.pose.pose.orientation.y = q[1]
        t.transform.rotation.y = q[1]
        odom_msg.pose.pose.orientation.z = q[2]
        t.transform.rotation.z = q[2]
        odom_msg.pose.pose.orientation.w = q[3]
        t.transform.rotation.w = q[3]
        
        self.Odom_pub()
        self.odom2_pub.publish(odom_msg)
        self.tf_broadcaster.sendTransform(t)
    
    def Odom_pub(self, msg, turtle_name, child_frame_id):
        pass
    #             # print(self.turtle_pose)
    # def pizza_callback(self, msg):
    #     # print(msg)
    #     self.pizza_pose[0] = msg.x
    #     self.pizza_pose[1] = msg.y
    #     if self.pizza_count == 0:
    #         self.give_pizza(self.pizza_pose)
        
    # def mouse_callback(self, msg):
    #     if self.pizza_count == 0:
    #         self.mouse_pose[0] = msg.x
    #         self.mouse_pose[1] = msg.y

    #     if self.pizza_count == 0:
    #         self.give_pizza(self.mouse_pose)
        # print(self.mouse_pose)
        
    # def mouseRviz_callback(self, msg):
    #     if self.pizza_count == 0:
    #         self.mouse_pose[0] = msg.pose.position.x
    #         self.mouse_pose[1] = msg.pose.position.y

    #     if self.pizza_count == 0:
    #         self.give_pizza(self.mouse_pose)
        # print(self.mouse_pose)
        
    # def turtle_spawn(self):
    #     pos_req = Spawn.Request()
    #     pos_req.x = 1.0
    #     pos_req.y = 1.0
    #     pos_req.theta = 0.0
    #     pos_req.name = 'turtle2'
    #     self.turtle_client.call_async(pos_req)
    #     # print(pos_req)
    
    # def give_pizza(self, pos):
    #     pos_req = GivePosition.Request()
    #     pos_req.x = pos[0]
    #     pos_req.y = pos[1]
    #     print(pos_req)
    #     self.pizza_client.call_async(pos_req)
    #     self.pizza_count += 1


    # def eat_pizza(self):
    #     self.eaten_client.call_async(Empty.Request())
    
    def timer_callback(self):
        pass
        # if self.turtle_count == 0:
        #     self.turtle_spawn()
        #     self.turtle_count = 1
            
        # dx = self.pizza_pose[0] - self.turtle_pose[0]
        # dy = self.pizza_pose[1] - self.turtle_pose[1]
        # d = math.sqrt(pow(dx, 2) + pow(dy, 2))
        # mouse_degree = math.degrees(math.acos((pow(dx, 2) + pow(d, 2) - pow(dy, 2)) / (2.0 * d * dx)))
        
        # if dy < 0:
        #     mouse_degree = -abs(mouse_degree)
        # da = mouse_degree - math.degrees(self.turtle_pose[2])
        
        # dA = math.degrees(math.atan2(math.cos(da), math.sin(da)))
        #     da = mouse_degree - math.degrees(self.turtle_pose[2])
        #     if dx < 0:     
        #         da = 360 - abs(da)
        #         print(da)
        #         if da > 200:
        #             da = 360 - da
        # else:
        #     da = mouse_degree - math.degrees(self.turtle_pose[2])

        # print(dx)
        # print(dy)
        # print(d)
        # print('---')
        # print(mouse_degree)
        # print(math.degrees(self.turtle_pose[2]))
        # print(da)
        # print('---') 
        # gdw = 0.05 * da
        # gd = 1.5 * d
        
        # if abs(gdw) < 1:
        #     self.eat_pizza()
        #     if abs(gdw) < 0.1:
        #         gdw = 0.0
        
        # if abs(gd) < 1:   
        #     self.eat_pizza() 
        #     self.pizza_count = 0
        #     if abs(gd) < 0.1:
        #         gd = 0.0
        # # print(gdw)
        # # print('---')
        # if self.pizza_count == 1:
        #     self.cmd_vel(gd,gdw)
        # self.eat_pizza()
        # print(self.pizza_count)

def main(args=None):
    rclpy.init(args=args)
    node = odom_publisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__':
    main()
