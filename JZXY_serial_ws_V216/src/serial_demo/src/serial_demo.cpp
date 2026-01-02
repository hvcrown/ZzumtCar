#include <memory>
#include <serial/serial.h>
#include "serial_demo.h"

class SerialDemo : public rclcpp::Node {
public:
    SerialDemo() : Node("serial_demo") {

        serial::Timeout to = serial::Timeout::simpleTimeout(100);
        sp.setPort("/dev/ttyUSB0");
        sp.setBaudrate(460800);
        sp.setTimeout(to);

        try
        {
            sp.open();
        }
        catch(serial::IOException& e)
        {
            RCLCPP_ERROR(this->get_logger(), "Port Error detected, exiting.");
            rclcpp::shutdown();
        }

        AGRICA_pub = this->create_publisher<msg_out::msg::JZXYAGRICA>("AGRICA_data", 10);
        AGRICAI_pub = this->create_publisher<msg_out::msg::JZXYAGRICAI>("AGRICAI_data", 10);
        IMU_pub = this->create_publisher<msg_out::msg::JZXYIMU>("IMU_data", 10);
        INS_pub = this->create_publisher<msg_out::msg::JZXYINS>("INS_data", 10);

        timer_ = this->create_wall_timer(std::chrono::milliseconds(1), std::bind(&SerialDemo::timer_callback, this));
    }

private:

    void timer_callback()
    {
        size_t n = sp.available();

        if(n!=0)
        {
            std::string g_str=sp.readline();
            if(g_str.find("$INSPVAE") != std::string::npos)
            {
                std::vector<string> ins = split(g_str, ",");
//                cout<<"INSPVAE data in"<<endl;
//                std::cout << "ins_size: " <<   ins.size() << std::endl;
//                cout<<g_str<<endl;
                if (ins.size() >= INSNAMENUM+1)
                {
                    readINSdata(g_str, insObs);
                    INS_pub->publish(insObs);
//                    cout<<"INSPVAE data pub"<<endl;
                }
            }
            else if(g_str.find("$RAWIMU") != std::string::npos)
            {
                std::vector<string> imu = split(g_str, ",");
//                cout<<"RAWIMU data in"<<endl;
//                std::cout << "imu_size: " <<   imu.size() << std::endl;
//                cout<<g_str<<endl;
                if (imu.size() >= IMUNAMENUM+1)
                {
                    readIMUdata(g_str, imuObs);
                    IMU_pub->publish(imuObs);
//                    cout<<"RAWIMU data pub"<<endl;
                }
            }
            else if(g_str.find("$AGRICA") != std::string::npos)
            {
                std::vector<string> agrica = split(g_str, ",");
//                cout<<"AGRICA data in"<<endl;
//                std::cout << "agrica_size: " <<   agrica.size() << std::endl;
//                cout<<g_str<<endl;
                if (agrica.size() >= AGRICANAMENUM+1)
                {
                    readAGRICAdata(g_str, agricaObs);
                    AGRICA_pub->publish(agricaObs);
//                    cout<<"AGRICA data pub"<<endl;
                }
            }
            else if(g_str.find("#AGRICA") != std::string::npos)
            {
                std::vector<string> agricai = split(g_str, ",");
//                std::string g_str_agricai=agricai[5]+","+agricai[17]+","+agricai[58]+","+agricai[38]+","+agricai[39]+","+agricai[40]+","+agricai[44]+","+agricai[46]+","+agricai[45]+"*\n";
                std::string g_str_agricai=agricai[5]+","+agricai[17]+","+agricai[58]+","+agricai[38]+","+agricai[39]+","+agricai[40]+","+agricai[44]+","+agricai[45]+","+agricai[46]+"*\n";
//                cout<<"#AGRICA data in"<<endl;
//                std::cout << "g_str_agricai: " <<   g_str_agricai.size() << std::endl;
//                cout << g_str_agricai <<endl;
                if (g_str_agricai.size() >= AGRICAINAMENUM+1)
                {
                    readAGRICAIdata(g_str_agricai, agricaiObs);
                    AGRICAI_pub->publish(agricaiObs);
//                    cout<<"AGRICAI data pub"<<endl;
                }
            }
        }
    }
    rclcpp::Publisher<msg_out::msg::JZXYAGRICA>::SharedPtr AGRICA_pub;
    rclcpp::Publisher<msg_out::msg::JZXYAGRICAI>::SharedPtr AGRICAI_pub;
    rclcpp::Publisher<msg_out::msg::JZXYIMU>::SharedPtr IMU_pub;
    rclcpp::Publisher<msg_out::msg::JZXYINS>::SharedPtr INS_pub;
    rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char **argv) {
    rclcpp::init(argc, argv);
    auto node = std::make_shared<SerialDemo>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}

