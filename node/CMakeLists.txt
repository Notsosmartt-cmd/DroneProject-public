cmake_minimum_required(VERSION 3.16)
project(shirt_node CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE RelWithDebInfo)
endif()
add_compile_options(-Wall -Wextra -Wpedantic)

# Core logic with no MAVSDK, OpenCV or NCNN dependency, so the unit tests build and run on their own
add_library(node_core STATIC
  src/config.cpp
  src/control/controller.cpp
  src/control/altitude_hold.cpp
  src/control/pose_history.cpp
  src/control/target_geometry.cpp
  src/control/follow.cpp
  src/control/ground_flow_geom.cpp
  src/control/route.cpp
  src/safety/state_machine.cpp
  src/log/csv_log.cpp
  src/target/sweep_source.cpp
  src/target/udp_source.cpp
  src/vision/truth_source.cpp
  src/vision/tracker.cpp
  src/vision/lock.cpp
  src/vision/identity_rules.cpp
  src/vision/frame_wire.cpp
  src/vision/imx500_decode.cpp
  src/vision/sim_noise.cpp
)
target_include_directories(node_core PUBLIC src)

enable_testing()
add_executable(node_tests tests/test_main.cpp)
target_link_libraries(node_tests PRIVATE node_core)
add_test(NAME node_tests COMMAND node_tests)
# Route mode (SIM_PLAN phase 10A step 5): its own test file and program
add_executable(route_tests tests/test_route.cpp)
target_link_libraries(route_tests PRIVATE node_core)
add_test(NAME route_tests COMMAND route_tests)

# The vision pipeline (phase 6) needs OpenCV; the YOLO detector and the shirt classifier need NCNN, and Gazebo
# camera frames need Gazebo's transport library. Each is optional: a build without one says so at run time.
#   NCNN on this PC: built in WSL and installed to ~/opt/ncnn; on the Pi: /usr/local (tools/pi_bench/install_node_deps.sh)
find_package(OpenCV QUIET COMPONENTS core imgproc imgcodecs videoio video)
find_package(Threads REQUIRED)
if(OpenCV_FOUND)
  add_library(node_vision STATIC
    src/vision/frame_source.cpp
    src/vision/flight_recorder.cpp
    src/vision/camera_source.cpp
    src/vision/colour.cpp
    src/vision/pipeline.cpp
    src/vision/ground_flow.cpp
  )
  target_link_libraries(node_vision PUBLIC node_core ${OpenCV_LIBS} Threads::Threads)
  target_include_directories(node_vision PUBLIC ${OpenCV_INCLUDE_DIRS})
  # The Pi camera (frame_source = camera) and the AI Camera's on-camera detector need libcamera (the Pi's
  # libcamera-dev); without it camera_source.cpp builds a stub that says so at run time.
  find_package(PkgConfig QUIET)
  if(PkgConfig_FOUND)
    pkg_check_modules(LIBCAMERA QUIET IMPORTED_TARGET libcamera)
  endif()
  if(LIBCAMERA_FOUND)
    target_link_libraries(node_vision PUBLIC PkgConfig::LIBCAMERA)
    target_compile_definitions(node_vision PRIVATE HAVE_LIBCAMERA)
  else()
    message(STATUS "libcamera not found: no Pi camera in this build")
  endif()
  find_package(ncnn QUIET)
  if(ncnn_FOUND)
    target_sources(node_vision PRIVATE src/vision/detector.cpp)
    target_link_libraries(node_vision PUBLIC ncnn)
    target_compile_definitions(node_vision PUBLIC HAVE_NCNN)
  else()
    message(WARNING "NCNN not found: the vision pipeline is built without the YOLO detector and the classifier")
  endif()
  find_package(gz-transport13 QUIET)
  find_package(gz-msgs10 QUIET)
  if(gz-transport13_FOUND AND gz-msgs10_FOUND)
    target_sources(node_vision PRIVATE src/vision/gz_frame_source.cpp)
    target_link_libraries(node_vision PUBLIC gz-transport13::core gz-msgs10::core)
    target_compile_definitions(node_vision PUBLIC HAVE_GZ)
    # Sends the simulation's camera frames to the Pi (phase 8)
    add_executable(frame_sender src/frame_sender.cpp)
    target_link_libraries(frame_sender PRIVATE node_vision)
  else()
    message(STATUS "Gazebo transport not found: no Gazebo camera frames in this build")
  endif()
  add_executable(vision_replay src/vision_replay.cpp)
  target_link_libraries(vision_replay PRIVATE node_vision)
  add_executable(crop_check src/crop_check.cpp)
  target_link_libraries(crop_check PRIVATE node_vision)
else()
  message(WARNING "OpenCV not found: building without the vision pipeline")
endif()

# The node itself needs MAVSDK. In this project MAVSDK is unpacked from its release .deb into
# ~/opt/mavsdk/usr on the PC (see docs/SIM_SETUP.md; pass -DCMAKE_PREFIX_PATH=$HOME/opt/mavsdk/usr) and installed
# system-wide on the Pi.
find_package(MAVSDK QUIET)
if(MAVSDK_FOUND)
  add_executable(shirt_node src/main.cpp src/link/px4_link.cpp)
  target_link_libraries(shirt_node PRIVATE node_core MAVSDK::mavsdk)
  if(OpenCV_FOUND)
    target_link_libraries(shirt_node PRIVATE node_vision)
    target_compile_definitions(shirt_node PRIVATE HAVE_VISION)
  endif()
else()
  message(WARNING "MAVSDK not found: building the unit tests only")
endif()
