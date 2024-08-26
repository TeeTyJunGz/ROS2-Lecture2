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

from turtlesim_plus_interfaces.srv import GivePosition
from std_srvs.srv import Empty


class controller(Node):
    def __init__(self):
        super().__init__('Controller_Node')
                
        self.cmd_vel_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle_callback, 10)
        self.mouse_sub = self.create_subscription(Point, '/mouse_position', self.mouse_callback, 10)
        self.mouseRviz_sub = self.create_subscription(PoseStamped, '/goal_pose', self.mouseRviz_callback, 10)
        
        self.pizza_client = self.create_client(GivePosition, 'spawn_pizza')
        self.eaten_client = self.create_client(Empty, '/turtle1/eat')

        self.create_timer(0.1, self.timer_callback)

        self.mouse_list = []
        self.turtle_pose = np.array([0.0, 0.0, 0.0]) #x, y, theta
        self.mouse_pose = np.array([0.0, 0.0]) #x, y
        self.mouseRviz_pose = np.array([0.0, 0.0]) #x, y
        self.pizza_count = 0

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

    def mouse_callback(self, msg):
        self.mouse_pose[0] = msg.x
        self.mouse_pose[1] = msg.y
        
        self.mouse_list.append(np.copy(self.mouse_pose))

        self.give_pizza(self.mouse_pose)
        
    def mouseRviz_callback(self, msg):
        self.mouse_pose[0] = msg.x
        self.mouse_pose[1] = msg.y
        
        self.mouse_list.append(np.copy(self.mouse_pose))
        
        self.give_pizza(self.mouse_pose)
        
    def give_pizza(self, pos):
        pos_req = GivePosition.Request()
        pos_req.x = pos[0]
        pos_req.y = pos[1]
        print(pos_req)
        self.pizza_client.call_async(pos_req)
        self.pizza_count += 1

    def eat_pizza(self):
        self.eaten_client.call_async(Empty.Request())
        self.pizza_count -= 1
    
    def timer_callback(self):
        d = 0
        dta = 0
        flag = 0
        
        if len(self.mouse_list) > 0:
            x, y = self.mouse_list[0]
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
        
        if abs(d) < 0.1 and flag == 1:
            gd = 0.0
            self.eat_pizza()
            self.mouse_list.pop(0)
            flag = 0
        

def main(args=None):
    rclpy.init(args=args)
    node = controller()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__':
    main()
