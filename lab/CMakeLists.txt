cmake_minimum_required(VERSION 3.18)
project(compiler LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(ANTLR_BUILD_CPP_TESTS OFF)
set(ANTLR_BUILD_STATIC OFF)
add_subdirectory(third_party/antlr4-runtime)

file(GLOB_RECURSE COMPILER_SOURCES CONFIGURE_DEPENDS src/*.cpp)
add_executable(compiler ${COMPILER_SOURCES})
target_include_directories(compiler PRIVATE src src/antlr)
target_link_libraries(compiler PRIVATE antlr4_shared)

option(BUILD_TESTING "Enable the public LLVM IR integration tests" OFF)
if(BUILD_TESTING)
    enable_testing()
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    add_test(NAME functional
        COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/test/integration/run-test.py
                --compiler $<TARGET_FILE:compiler>)
endif()
