cmake_minimum_required(VERSION 3.15)
project(protovalidate-cc LANGUAGES CXX)

find_package(absl REQUIRED CONFIG)
find_package(Protobuf REQUIRED CONFIG)
find_package(re2 REQUIRED CONFIG)
find_package(cel-cpp REQUIRED CONFIG)

set(PROTO_ROOT ${CMAKE_CURRENT_SOURCE_DIR}/protovalidate/proto/protovalidate)
set(PROTO_GEN_DIR ${CMAKE_CURRENT_BINARY_DIR}/gen)
file(MAKE_DIRECTORY ${PROTO_GEN_DIR})

add_library(protovalidate_proto STATIC ${PROTO_ROOT}/buf/validate/validate.proto)
target_link_libraries(protovalidate_proto PUBLIC protobuf::libprotobuf)
target_include_directories(protovalidate_proto PUBLIC ${PROTO_GEN_DIR})
protobuf_generate(
    TARGET protovalidate_proto
    LANGUAGE cpp
    PROTOC_OUT_DIR ${PROTO_GEN_DIR}
    IMPORT_DIRS ${PROTO_ROOT} ${PROTOBUF_IMPORT_PATH}
)

set(CC_ROOT ${CMAKE_CURRENT_SOURCE_DIR}/protovalidate-cc)
file(GLOB_RECURSE PROTOVALIDATE_CC_SOURCES
    ${CC_ROOT}/buf/validate/*.cc
)
list(FILTER PROTOVALIDATE_CC_SOURCES EXCLUDE REGEX ".*_test\\.cc$")
list(FILTER PROTOVALIDATE_CC_SOURCES EXCLUDE REGEX "/conformance/")

add_library(protovalidate_cc ${PROTOVALIDATE_CC_SOURCES})
target_include_directories(protovalidate_cc PUBLIC ${CC_ROOT})
target_link_libraries(protovalidate_cc PUBLIC
    cel-cpp::cel-cpp
    protovalidate_proto
    absl::status
    absl::statusor
    absl::strings
    absl::flat_hash_map
    absl::flat_hash_set
    re2::re2
)
if(MSVC)
    target_compile_features(protovalidate_cc PUBLIC cxx_std_20)
else()
    target_compile_features(protovalidate_cc PUBLIC cxx_std_17)
endif()

include(GNUInstallDirs)
install(TARGETS protovalidate_cc protovalidate_proto
        ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
        LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
        RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(DIRECTORY ${CC_ROOT}/buf DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
        FILES_MATCHING PATTERN "*.h")
install(DIRECTORY ${PROTO_GEN_DIR}/buf DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
        FILES_MATCHING PATTERN "*.h")
