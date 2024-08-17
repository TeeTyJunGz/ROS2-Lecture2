#!/usr/bin/python3

from lecture2.dummy_module import dummy_function, dummy_var
import rclpy
import numpy as np
from rclpy.node import Node

from geometry_msgs.msg import Twist, Point
from turtlesim.msg import Pose

from turtlesim_plus_interfaces.srv import GivePosition
from std_srvs.srv import Empty

class DummyNode(Node):
    def __init__(self):
        super().__init__('dummy_node')
        
        self.cmd_vel_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle_callback, 10)
        self.mouse_sub = self.create_subscription(Point, '/mouse_position', self.mouse_callback, 10)
        
        self.pizza_client = self.create_client(GivePosition, 'spawn_pizza')
        self.eaten_client = self.create_client(Empty, 'turtle1/eat')

        self.create_timer(1, self.timer_callback)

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
        # print(self.turtle_pose)

    def mouse_callback(self, msg):
        self.mouse_pose[0] = msg.x
        self.mouse_pose[1] = msg.y

        self.give_pizza(self.mouse_pose)
        # print(self.mouse_pose)

    def give_pizza(self, pos):
        pos_req = GivePosition.Request()
        pos_req.x = pos[0]
        pos_req.y = pos[1]
        print(pos_req)
        self.pizza_client.call_async(pos_req)

    def timer_callback(self):
        self.cmd_vel(2.0,2.0)
        #  print(self.turtle_pose)

def main(args=None):
    rclpy.init(args=args)
    node = DummyNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__=='__main__':
    main()
