// Empty shapes in place of MAVSDK's, so that the node's own px4_link.hpp compiles; stand_ins.cpp does the work.
#pragma once
#include <memory>
namespace mavsdk {
class Mavsdk {};
class System {};
class Action {};
class Offboard {};
class Telemetry {};
class Mocap {};
class Tune {};
class ServerUtility {};
} // namespace mavsdk
