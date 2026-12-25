cmake_minimum_required(VERSION 3.16)
project(BolaBumerangue LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Tipo de build" FORCE)
endif()

# Usa a Raylib instalada no sistema; se não houver, baixa a 5.5 automaticamente.
find_package(raylib 5.5 QUIET)
if(NOT raylib_FOUND)
    include(FetchContent)
    set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
    set(BUILD_GAMES OFF CACHE BOOL "" FORCE)
    set(CMAKE_POLICY_VERSION_MINIMUM 3.5) # compatibilidade com CMake 4.x
    if(POLICY CMP0135)
        cmake_policy(SET CMP0135 NEW)
    endif()
    FetchContent_Declare(raylib
        URL https://github.com/raysan5/raylib/archive/refs/tags/5.5.tar.gz)
    FetchContent_MakeAvailable(raylib)
endif()

add_executable(bola_bumerangue
    src/main.cpp
    src/Game.cpp
    src/GameRender.cpp
    src/Player.cpp
    src/Ball.cpp
    src/Enemy.cpp
    src/Boss.cpp
    src/CameraController.cpp
    src/Particles.cpp
    src/Audio.cpp
    src/StageData.cpp
    src/Scenery.cpp
    src/Sprites.cpp
    src/Creator.cpp
    src/Backdrop.cpp
    src/Progress.cpp
    src/Ride.cpp
    src/Kid.cpp
    src/MapScreen.cpp
)
target_link_libraries(bola_bumerangue PRIVATE raylib)
if(MINGW)
    # Embute libstdc++/libgcc: evita pegar DLLs antigas de outros programas no PATH.
    target_link_options(bola_bumerangue PRIVATE -static)
endif()

if(MSVC)
    target_compile_options(bola_bumerangue PRIVATE /W3 /utf-8)
    set_property(DIRECTORY PROPERTY VS_STARTUP_PROJECT bola_bumerangue)
else()
    target_compile_options(bola_bumerangue PRIVATE -Wall -Wextra)
endif()
