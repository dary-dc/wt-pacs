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

# Built by the workflow: the Rust core into rust/<ABI>/, the decoders it calls into native/<ABI>/ (packaged).
add_library(rn_page_core STATIC IMPORTED)
set_target_properties(rn_page_core PROPERTIES IMPORTED_LOCATION ${CMAKE_SOURCE_DIR}/rust/${ANDROID_ABI}/librn_page_core.a)
add_library(decode SHARED IMPORTED)
# The decoders' library has no SONAME: without NO_SONAME the app would need it by this build's path.
set_target_properties(decode PROPERTIES IMPORTED_LOCATION ${CMAKE_SOURCE_DIR}/native/${ANDROID_ABI}/libdecode.so IMPORTED_NO_SONAME TRUE)

find_library(LOG_LIB log)

# What the Rust staticlib asks the linker for: `cargo rustc -- --print native-static-libs`.
target_link_libraries(${PACKAGE_NAME} rn_page_core decode ${LOG_LIB} android unwind dl m)
