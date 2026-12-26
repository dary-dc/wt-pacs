project(RnPageCore)
cmake_minimum_required(VERSION 3.9.0)

set (PACKAGE_NAME RnPageCore)
set (CMAKE_CXX_STANDARD 20)

add_library(${PACKAGE_NAME} SHARED
        src/main/cpp/cpp-adapter.cpp
        ../cpp/HybridCore.cpp
)

include(${CMAKE_SOURCE_DIR}/../nitrogen/generated/android/RnPageCore+autolinking.cmake)

include_directories("src/main/cpp" "../cpp")

# The Rust core and the decoders it calls, built by the workflow into native/<ABI>/.
set (NATIVE ${CMAKE_SOURCE_DIR}/native/${ANDROID_ABI})
add_library(rn_page_core STATIC IMPORTED)
set_target_properties(rn_page_core PROPERTIES IMPORTED_LOCATION ${NATIVE}/librn_page_core.a)
add_library(decode SHARED IMPORTED)
set_target_properties(decode PROPERTIES IMPORTED_LOCATION ${NATIVE}/libdecode.so)

find_library(LOG_LIB log)

target_link_libraries(${PACKAGE_NAME} rn_page_core decode ${LOG_LIB} android dl m)
