cmake_minimum_required(VERSION 3.16)
project(shirt_node CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()
add_compile_options(-Wall -Wextra -Wpedantic)

# Core logic with no MAVSDK dependency, so the unit tests build and run on their own
add_library(node_core STATIC
  src/config.cpp
  src/control/controller.cpp
  src/control/altitude_hold.cpp
  src/safety/state_machine.cpp
  src/log/csv_log.cpp
  src/target/sweep_source.cpp
  src/target/udp_source.cpp
)
target_include_directories(node_core PUBLIC src)

enable_testing()
add_executable(node_tests tests/test_main.cpp)
target_link_libraries(node_tests PRIVATE node_core)
add_test(NAME node_tests COMMAND node_tests)

# The node itself needs MAVSDK. In this project MAVSDK is unpacked from its release .deb into
# ~/opt/mavsdk/usr (see docs/SIM_SETUP.md); pass -DCMAKE_PREFIX_PATH=$HOME/opt/mavsdk/usr
find_package(MAVSDK QUIET)
if(MAVSDK_FOUND)
  add_executable(shirt_node src/main.cpp src/link/px4_link.cpp)
  target_link_libraries(shirt_node PRIVATE node_core MAVSDK::mavsdk)
else()
  message(WARNING "MAVSDK not found: building the unit tests only")
endif()
