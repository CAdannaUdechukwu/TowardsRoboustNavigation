#include <cstdio>
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <sensor_msgs/msg/point_cloud2.hpp>
#include <sensor_msgs/msg/laser_scan.hpp>
#include <pcl/point_types.h>
#include <pcl_conversions/pcl_conversions.h>
#include <tf2_ros/buffer.h>
#include <tf2_ros/transform_listener.h>
#include <geometry_msgs/msg/transform_stamped.hpp>
#include <chrono>

using std::placeholders::_1;

class NegativeDetection : public rclcpp::Node {
    protected:
        rclcpp::Subscription<sensor_msgs::msg::PointCloud2>::SharedPtr pointsSub;
        rclcpp::Publisher<sensor_msgs::msg::PointCloud2>::SharedPtr pointsPub;

        pcl::PointCloud<pcl::PointXYZ> lastpc;

        // TF2 buffer and listener
        std::shared_ptr<tf2_ros::Buffer> tfBuffer;
        std::shared_ptr<tf2_ros::TransformListener> tfListener;

        // Frames
        std::string baseFrame, sensorFrame;

        // Sensor position variables
        float sensorX, sensorY, sensorZ;
        double maxNegativeHeight;

        void pc_callback(sensor_msgs::msg::PointCloud2::SharedPtr msg) {
            pcl::PCLPointCloud2 cloud2;
            // ROS2 Pointcloud2 to PCL Pointcloud2
            pcl_conversions::toPCL(*msg,cloud2);    
            // PCL Pointcloud2 to templated form
            pcl::fromPCLPointCloud2(cloud2,lastpc);
            // RCLCPP_INFO(this->get_logger(),"New point cloud: %d points",int(lastpc.size()));
            sensor_msgs::msg::PointCloud2 filtered = findHoles();
            filtered.header.frame_id = sensorFrame;
            filtered.header.stamp = rclcpp::Clock().now();
            pointsPub->publish(filtered);
        }



        sensor_msgs::msg::PointCloud2 findHoles() {
            pcl::PointCloud<pcl::PointXYZ> modifiedCloud;

            for (const auto& point : lastpc.points) {
                if (point.y > -maxNegativeHeight+sensorZ) {  // Identify negative points

                    float t_ground = (-sensorZ) / (point.y + sensorZ);
                    pcl::PointXYZ newPoint;
                    newPoint.x = -(sensorX + t_ground * (point.x - sensorX));
                    newPoint.z = sensorY - t_ground * (point.z - sensorY);
                    newPoint.y = 0.1;  // Add new point at height 0.0 in relation to the camera
                    modifiedCloud.points.push_back(newPoint);
                }
            }

            // Update cloud properties
            modifiedCloud.width = modifiedCloud.points.size();
            modifiedCloud.height = 1;
            modifiedCloud.is_dense = true;
            
            // Convert back to ROS PointCloud2
            pcl::PCLPointCloud2 modifiedPCLCloud2;
            pcl::toPCLPointCloud2(modifiedCloud, modifiedPCLCloud2);

            sensor_msgs::msg::PointCloud2 modifiedROSCloud;
            pcl_conversions::fromPCL(modifiedPCLCloud2, modifiedROSCloud);

            return modifiedROSCloud;
        }

    public:
        NegativeDetection() : rclcpp::Node("negative_detection") {
        // Initialize TF buffer and listener
        tfBuffer = std::make_shared<tf2_ros::Buffer>(this->get_clock());
        tfListener = std::make_shared<tf2_ros::TransformListener>(*tfBuffer);

        this->declare_parameter<double>("max_negative_height", -0.1);
        maxNegativeHeight = this->get_parameter("max_negative_height").as_double();
        this->declare_parameter<std::string>("base_frame", "base_link");
        baseFrame = this->get_parameter("base_frame").as_string();
        this->declare_parameter<std::string>("sensor_frame", "camera_depth_optical_frame");
        sensorFrame = this->get_parameter("sensor_frame").as_string();

        // Retrieve the Sensor position
        try {
            rclcpp::sleep_for(std::chrono::milliseconds(500));
            geometry_msgs::msg::TransformStamped transformStamped = 
                tfBuffer->lookupTransform(baseFrame, sensorFrame, tf2::TimePointZero);

            // Extract sensor's position from the transform
            sensorX = transformStamped.transform.translation.x;
            sensorY = transformStamped.transform.translation.y;
            sensorZ = transformStamped.transform.translation.z;

            RCLCPP_INFO(this->get_logger(), "Sensor Position: X=%.2f, Y=%.2f, Z=%.2f", sensorX, sensorY, sensorZ);
        } catch (const tf2::TransformException & ex) {
            RCLCPP_WARN(this->get_logger(), "Could not get transform: %s", ex.what());
        }

	    auto qos_profile = rclcpp::QoS(rclcpp::QoSInitialization::from_rmw(rmw_qos_profile_default));
            qos_profile.reliability(RMW_QOS_POLICY_RELIABILITY_BEST_EFFORT);
            
            pointsSub = this->create_subscription<sensor_msgs::msg::PointCloud2>("/points",qos_profile,
                    std::bind(&NegativeDetection::pc_callback,this,std::placeholders::_1));
            pointsPub = this->create_publisher<sensor_msgs::msg::PointCloud2>("/points_negative",qos_profile);

        }

};

int main(int argc, char ** argv)
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<NegativeDetection>());
    rclcpp::shutdown();
}
