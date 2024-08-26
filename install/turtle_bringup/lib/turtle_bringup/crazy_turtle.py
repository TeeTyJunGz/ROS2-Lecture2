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


class crazy_turtle(Node):
    def __init__(self):
        super().__init__('crazy_turtle_Node')
        
        # self.tf_broadcaster = TransformBroadcaster(self)
        
        self.cmd_vel_pub = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)
        # self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        
        self.pose_sub = self.create_subscription(Pose, '/turtle2/pose', self.turtle_callback, 10)
        self.posePizza_sub = self.create_subscription(Pose, '/crazy_pizza', self.pizza_callback, 10)
        
        # self.mouse_sub = self.create_subscription(Point, '/mouse_position', self.mouse_callback, 10)
        # self.mouseRviz_sub = self.create_subscription(PoseStamped, '/goal_pose', self.mouseRviz_callback, 10)
        
        self.turtle_client = self.create_client(Spawn, '/spawn_turtle')
        self.pizza_client = self.create_client(GivePosition, 'spawn_pizza')
        self.eaten_client = self.create_client(Empty, '/turtle2/eat')

        self.create_timer(0.1, self.timer_callback)

        self.pizza_list = []
        self.turtle_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta
        self.pizza_pose = np.array([0.0, 0.0])
        self.mouse_pose = np.array([0.0, 0.0]) #x, y
        self.mouseRviz_pose = np.array([0.0, 0.0]) #x, y
        self.pizza_count = 0
        self.turtle_count = 0

    def cmd_vel(self, v, w):
        msg = Twist()
        msg.linear.x = v
        msg.angular.z = w
        self.cmd_vel_pub.publish(msg)

    def turtle_callback(self, msg):
        self.turtle_pose[0] = msg.x
        self.turtle_pose[1] = msg.y
        self.turtle_pose[2] = msg.theta
        
    def pizza_callback(self, msg):
        # print(msg)
        self.pizza_pose[0] = msg.x
        self.pizza_pose[1] = msg.y
        self.pizza_list.append(np.copy(self.pizza_pose))

        self.give_pizza(self.pizza_pose)
        
    def turtle_spawn(self):
        pos_req = Spawn.Request()
        pos_req.x = 1.0
        pos_req.y = 1.0
        pos_req.theta = 0.0
        pos_req.name = 'turtle2'
        self.turtle_client.call_async(pos_req)
    
    def give_pizza(self, pos):
        pos_req = GivePosition.Request()
        pos_req.x = pos[0]
        pos_req.y = pos[1]
        self.pizza_client.call_async(pos_req)
        self.pizza_count += 1

    def eat_pizza(self):
        self.eaten_client.call_async(Empty.Request())
        self.pizza_count -= 1

    
    def timer_callback(self):
        d = 0
        dta = 0
        flag = 0
        
        if self.turtle_count < 1:
            self.turtle_spawn()
            self.turtle_count += 1
        
        if len(self.pizza_list) > 0:
            x, y = self.pizza_list[0]
            dx = x - self.turtle_pose[0]
            dy = y - self.turtle_pose[1]

            d = math.sqrt(pow(dx, 2) + pow(dy, 2))
            mouse_angle = math.atan2(dy, dx)
            turtle_angle = self.turtle_pose[2]
            angular_diff = mouse_angle - turtle_angle
            dta = math.atan2(math.sin(angular_diff), math.cos(angular_diff))
            flag = 1
        
        gdw = 0.2 * math.degrees(dta)
        gd = 3.0 * d
        
        self.cmd_vel(gd,gdw)
        
        if abs(d) < 0.2 and flag == 1:
            gd = 0.0
            self.eat_pizza()
            self.pizza_list.pop(0)
            flag = 0

def main(args=None):
    rclpy.init(args=args)
    node = crazy_turtle()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__':
    main()
