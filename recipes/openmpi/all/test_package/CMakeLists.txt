cmake_minimum_required(VERSION 3.15)
project(test_package LANGUAGES C)

find_package(MPI REQUIRED CONFIG)

add_executable(${PROJECT_NAME} test_package.c)
target_link_libraries(${PROJECT_NAME} PRIVATE MPI::MPI_C)

# variables of CMake's FindMPI module, used e.g. by HDF5
if(NOT MPI_C_FOUND OR MPI_VERSION VERSION_LESS 3)
    message(FATAL_ERROR "FindMPI variables not set: MPI_C_FOUND=${MPI_C_FOUND} MPI_VERSION=${MPI_VERSION}")
endif()
include(CheckSymbolExists)
set(CMAKE_REQUIRED_LIBRARIES "${MPI_C_LIBRARIES}")
set(CMAKE_REQUIRED_INCLUDES "${MPI_C_INCLUDE_DIRS}")
check_symbol_exists(MPI_Ibarrier "mpi.h" HAVE_MPI_IBARRIER)
if(NOT HAVE_MPI_IBARRIER)
    message(FATAL_ERROR "MPI_Ibarrier not found with MPI_C_LIBRARIES and MPI_C_INCLUDE_DIRS")
endif()

add_executable(${PROJECT_NAME}_variables test_package.c)
target_include_directories(${PROJECT_NAME}_variables PRIVATE ${MPI_C_INCLUDE_DIRS})
target_link_libraries(${PROJECT_NAME}_variables PRIVATE ${MPI_C_LIBRARIES})
