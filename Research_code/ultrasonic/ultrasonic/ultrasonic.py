#!/usr/bin/env python3

import serial
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2, PointField
import struct

class UltrasonicDistancePublisher(Node):
    def __init__(self, port="/dev/ttyACM0", baudrate=57600):
        super().__init__("ultrasonic_distance_publisher")

        # Publisher: We'll publish a single distance as a Float32
        self.publisher = self.create_publisher(PointCloud2, "ultrasonic_distance", 10)

        # Open the serial port
        self.ser = serial.Serial(port, baudrate, timeout=1)

        # Create a timer to periodically read from the sensor (1 Hz)
        self.timer = self.create_timer(0.01, self.read_from_serial)

    def read_from_serial(self):
        try:
            # Read a full line (delimited by '\n') from Arduino
            line = self.ser.readline().decode().strip()
            if line:
                # Try to parse the line as a float distance
                distance_cm = float(line)
                
                # Generate point cloud
                points=[]
                i = -0.22
                while i <= 0.22:
                    y = i
                    z = 0.2
                    x = distance_cm/100 + 0.12
                    points.append((x, y, z))
                    i+=0.01
                pointcloud_msg = PointCloud2()
                pointcloud_msg.height = 1
                pointcloud_msg.width = len(points)
                pointcloud_msg.is_dense = True
                pointcloud_msg.point_step = 12  # 4 bytes each for x, y, z
                pointcloud_msg.row_step = pointcloud_msg.point_step * len(points)
                pointcloud_msg.fields = [
                    PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
                    PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
                    PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1),
                ]
                binary_data = b''.join([struct.pack('fff', *point) for point in points])
                pointcloud_msg.data = binary_data
                pointcloud_msg.header.frame_id = "base_link"
                pointcloud_msg.header.stamp = rclpy.clock.Clock().now().to_msg()


                # Create a Float32 message
                #msg = Float32(data=distance_cm)
                # Publish it
                self.publisher.publish(pointcloud_msg)
                # Log what we published
                #self.get_logger().info(f"Publishing distance: {distance_cm:.2f} cm")


        except ValueError:
            # If the line wasn't a valid float
            self.get_logger().warn(f"Received invalid distance data ")
        except Exception as e:
            # Catch other possible errors
            self.get_logger().error(f"Error reading from serial: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = UltrasonicDistancePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()