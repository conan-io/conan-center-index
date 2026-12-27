cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES CXX)

option(BURAQ_TEST_GLAZE "Also exercise buraq/codecs/glaze.hpp" OFF)
option(BURAQ_TEST_NLOHMANN "Also exercise buraq/codecs/nlohmann.hpp" OFF)

find_package(buraq CONFIG REQUIRED)

add_executable(${PROJECT_NAME} test_package.cpp)
target_link_libraries(${PROJECT_NAME} PRIVATE buraq::buraq)

if (BURAQ_TEST_GLAZE)
    find_package(glaze CONFIG REQUIRED)
    target_link_libraries(${PROJECT_NAME} PRIVATE glaze::glaze)
    target_compile_definitions(${PROJECT_NAME} PRIVATE BURAQ_TEST_GLAZE)
    target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_23)
else ()
    target_compile_features(${PROJECT_NAME} PRIVATE cxx_std_20)
endif ()

if (BURAQ_TEST_NLOHMANN)
    find_package(nlohmann_json CONFIG REQUIRED)
    target_link_libraries(${PROJECT_NAME} PRIVATE nlohmann_json::nlohmann_json)
    target_compile_definitions(${PROJECT_NAME} PRIVATE BURAQ_TEST_NLOHMANN)
endif ()
