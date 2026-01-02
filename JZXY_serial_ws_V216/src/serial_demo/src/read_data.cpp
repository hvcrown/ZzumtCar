//
// Created by tb on 22-4-21.
//

#include "read_data.h"

std::vector<string> split(const string& str, const string& delim)
{
    std::vector<string> res;
    if ("" == str) return res;

    char * strs = new char[str.length() + 1];
    strcpy(strs, str.c_str());

    char * d = new char[delim.length() + 1];
    strcpy(d, delim.c_str());

    char *p = strtok(strs, d);
    while (p != NULL) {
        string s = p;
        res.push_back(s);
        p = strtok(NULL, d);
    }
    return res;
}

void readIMUdata(const std::string &line, msg_out::msg::JZXYIMU &imuObs)
{

    std::stringstream  lineStream(line);
    std::string        dataRecord[IMUNAMENUM+1];
    for (int i = 0; i < IMUNAMENUM; ++i) {
        std::getline(lineStream, dataRecord[i], ',');
//        cout<<i<<"="<<dataRecord[i]<<endl;
    }
    std::getline(lineStream, dataRecord[IMUNAMENUM], '*');
//    cout<<IMUNAMENUM<<"="<<dataRecord[IMUNAMENUM]<<endl;

    imuObs.weekno=int(std::stod(dataRecord[1]));
    imuObs.secondofweek=std::stod(dataRecord[2]);
    imuObs.gyro_x=std::stod(dataRecord[3]);
    imuObs.gyro_y=std::stod(dataRecord[4]);
    imuObs.gyro_z=std::stod(dataRecord[5]);
    imuObs.acce_x=std::stod(dataRecord[6]);
    imuObs.acce_y=std::stod(dataRecord[7]);
    imuObs.acce_z=std::stod(dataRecord[8]);
    imuObs.temp=std::stod(dataRecord[9]);
    imuObs.reserve=int(std::stod(dataRecord[10]));

}

void readAGRICAdata(const std::string &line, msg_out::msg::JZXYAGRICA &agricaObs)
{
    std::stringstream  lineStream(line);
    std::string        dataRecord[AGRICANAMENUM+1];

    for (int i = 0; i < AGRICANAMENUM; ++i) {
        std::getline(lineStream, dataRecord[i], ',');
//        cout<<i<<"="<<dataRecord[i]<<endl;
    }
    std::getline(lineStream, dataRecord[AGRICANAMENUM], '*');
//    cout<<AGRICANAMENUM<<"="<<dataRecord[AGRICANAMENUM]<<endl;

    agricaObs.gpsweeknum=int(std::stod(dataRecord[1]));
    agricaObs.gpsweeksecs=std::stod(dataRecord[2]);
    agricaObs.heading=std::stod(dataRecord[3]);
    agricaObs.speed=std::stod(dataRecord[4]);
    agricaObs.velocityofnorth=std::stod(dataRecord[5]);
    agricaObs.velocityofeast=std::stod(dataRecord[6]);
    agricaObs.velocityofup=std::stod(dataRecord[7]);
    agricaObs.xigema_vx=std::stod(dataRecord[8]);
    agricaObs.xigema_vy=std::stod(dataRecord[9]);
    agricaObs.xigema_vz=std::stod(dataRecord[10]);
    agricaObs.lat=std::stod(dataRecord[11]);
    agricaObs.lon=std::stod(dataRecord[12]);
    agricaObs.alt=std::stod(dataRecord[13]);
    agricaObs.xigema_lat=std::stod(dataRecord[14]);
    agricaObs.xigema_lon=std::stod(dataRecord[15]);
    agricaObs.xigema_alt=std::stod(dataRecord[16]);
    agricaObs.pitch=std::stod(dataRecord[17]);
    agricaObs.roll=std::stod(dataRecord[18]);
    agricaObs.undulation=std::stod(dataRecord[19]);
    agricaObs.headstd=std::stod(dataRecord[20]);
    agricaObs.gnssstatus=int(std::stod(dataRecord[21]));
    agricaObs.bposqual=int(std::stod(dataRecord[22]));
    agricaObs.bheadingqual=int(std::stod(dataRecord[23]));
    agricaObs.bnsv1=int(std::stod(dataRecord[24]));
    agricaObs.bnsv2=int(std::stod(dataRecord[25]));
    agricaObs.blocationflag=int(std::stod(dataRecord[26]));
    agricaObs.balignmentflag=int(std::stod(dataRecord[27]));
    agricaObs.pkdd0=std::stod(dataRecord[28]);
    agricaObs.pkdd1=std::stod(dataRecord[29]);

}

void readAGRICAIdata(const std::string &line, msg_out::msg::JZXYAGRICAI &agricaiObs)
{
    std::stringstream  lineStream(line);
    std::string        dataRecord[AGRICAIOUTNUM+1];

    for (int i = 0; i < AGRICAIOUTNUM; ++i) {
        std::getline(lineStream, dataRecord[i], ',');
//        cout<<i<<"="<<dataRecord[i]<<endl;
    }
    std::getline(lineStream, dataRecord[AGRICAIOUTNUM], '*');
//    cout<<AGRICANAMENUM<<"="<<dataRecord[AGRICANAMENUM]<<endl;

    agricaiObs.gpsweeksecs=std::stod(dataRecord[0])/1000.0;
    agricaiObs.gnssstatus=std::stod(dataRecord[1]);
    agricaiObs.heading=std::stod(dataRecord[2]);
    agricaiObs.lat=std::stod(dataRecord[3]);
    agricaiObs.lon=std::stod(dataRecord[4]);
    agricaiObs.alt=std::stod(dataRecord[5]);
    agricaiObs.xigema_lat=std::stod(dataRecord[6]);
    agricaiObs.xigema_lon=std::stod(dataRecord[7]);
    agricaiObs.xigema_alt=std::stod(dataRecord[8]);

}

void readINSdata(const std::string &line, msg_out::msg::JZXYINS &insObs)
{
    std::stringstream  lineStream(line);
    std::string        dataRecord[INSNAMENUM+1];
    for (int i = 0; i < INSNAMENUM; ++i) {
        std::getline(lineStream, dataRecord[i], ',');
//        cout<<i<<"="<<dataRecord[i]<<endl;
    }
    std::getline(lineStream, dataRecord[INSNAMENUM], '*');
//    cout<<INSNAMENUM<<"="<<dataRecord[INSNAMENUM]<<endl;

    insObs.weekno=int(std::stod(dataRecord[1]));
    insObs.secondofweek=std::stod(dataRecord[2]);
    insObs.latitude=std::stod(dataRecord[3]);
    insObs.longitude=std::stod(dataRecord[4]);
    insObs.altitude=std::stod(dataRecord[5]);
    insObs.ellipsoidalalt=std::stod(dataRecord[6]);
    insObs.latstd=std::stod(dataRecord[7]);
    insObs.logstd=std::stod(dataRecord[8]);
    insObs.altstd=std::stod(dataRecord[9]);
    insObs.eastspeed=std::stod(dataRecord[10]);
    insObs.northspeed=std::stod(dataRecord[11]);
    insObs.upperspeed=std::stod(dataRecord[12]);
    insObs.eastspeedstd=std::stod(dataRecord[13]);
    insObs.northspeedstd=std::stod(dataRecord[14]);
    insObs.upperspeedstd=std::stod(dataRecord[15]);
    insObs.pitch=std::stod(dataRecord[16]);
    insObs.roll=std::stod(dataRecord[17]);
    insObs.courseang=std::stod(dataRecord[18]);
    insObs.pitchstd=std::stod(dataRecord[19]);
    insObs.rollstd=std::stod(dataRecord[20]);
    insObs.courseangstd=std::stod(dataRecord[21]);
    insObs.nsv1=std::stod(dataRecord[22]);
    insObs.alignstatus=int(std::stod(dataRecord[23]));
    insObs.budrstatus=std::stod(dataRecord[24]);
    insObs.odo_state=int(std::stod(dataRecord[25]));
    insObs.udr_confidence=int(std::stod(dataRecord[26]));

}
