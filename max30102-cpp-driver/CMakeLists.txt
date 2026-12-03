# Generated Cmake Pico project file

cmake_minimum_required(VERSION 3.13)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Initialise pico_sdk from installed location
# (note this can come from environment, CMake cache etc)

# == DO NOT EDIT THE FOLLOWING LINES for the Raspberry Pi Pico VS Code Extension to work ==
if(WIN32)
    set(USERHOME $ENV{USERPROFILE})
else()
    set(USERHOME $ENV{HOME})
endif()
set(sdkVersion 2.3.1)
set(toolchainVersion 15_2_Rel1)
set(picotoolVersion 2.3.1)
set(picoVscode ${USERHOME}/.pico-sdk/cmake/pico-vscode.cmake)
if (EXISTS ${picoVscode})
    include(${picoVscode})
endif()
# ====================================================================================
set(PICO_BOARD pico2 CACHE STRING "Board type")

# Pull in Raspberry Pi Pico SDK (must be before project)
include(pico_sdk_import.cmake)

project(max30102-cpp-driver C CXX ASM)

# Initialise the Raspberry Pi Pico SDK
pico_sdk_init()

set(FREERTOS_KERNEL_PATH
    "${CMAKE_CURRENT_LIST_DIR}/../external/FreeRTOS-Kernel"
)

add_subdirectory(
    "${FREERTOS_KERNEL_PATH}/portable/ThirdParty/Community-Supported-Ports/GCC/RP2350_ARM_NTZ"
    "${CMAKE_CURRENT_BINARY_DIR}/freertos"
)

# Add executable. Default name is the project name, version 0.1

add_executable(max30102-cpp-driver 
    main.cpp 
    MAX30102.cpp
    PicoI2C.cpp    
)

pico_set_program_name(max30102-cpp-driver "max30102-cpp-driver")
pico_set_program_version(max30102-cpp-driver "0.1")

# Modify the below lines to enable/disable output over UART/USB
pico_enable_stdio_uart(max30102-cpp-driver 0)
pico_enable_stdio_usb(max30102-cpp-driver 1)

# Add the standard library to the build
target_link_libraries(max30102-cpp-driver
    pico_stdlib
    hardware_i2c
    hardware_clocks
    FreeRTOS-Kernel
    FreeRTOS-Kernel-Heap4
)

# Add the standard include files to the build
target_include_directories(max30102-cpp-driver PRIVATE
        ${CMAKE_CURRENT_LIST_DIR}
)

pico_add_extra_outputs(max30102-cpp-driver)

# Standalone FIR performance benchmark
add_executable(fir_benchmark
    fir_benchmark.cpp
)

pico_set_program_name(fir_benchmark "fir_benchmark")
pico_set_program_version(fir_benchmark "0.1")

pico_enable_stdio_uart(fir_benchmark 0)
pico_enable_stdio_usb(fir_benchmark 1)

target_link_libraries(fir_benchmark
    pico_stdlib
    hardware_timer
    hardware_clocks
)

target_include_directories(fir_benchmark PRIVATE
    ${CMAKE_CURRENT_LIST_DIR}
)

pico_add_extra_outputs(fir_benchmark)