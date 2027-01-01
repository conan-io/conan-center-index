cmake_minimum_required(VERSION 3.15)
project(test_package C)

if (NOT DEFINED ENV{SUPPORT_PATH})
    message(FATAL_ERROR "SUPPORT_PATH environment variable not defined")
endif()

# Generate at configure time, since the set of generated files depends on asn1c version
set(GENERATED_DIR "${CMAKE_CURRENT_BINARY_DIR}/generated")
file(MAKE_DIRECTORY "${GENERATED_DIR}")
execute_process(
  COMMAND asn1c -S "$ENV{SUPPORT_PATH}" "${CMAKE_CURRENT_SOURCE_DIR}/MyModule.asn1"
  WORKING_DIRECTORY "${GENERATED_DIR}"
  RESULT_VARIABLE ASN1C_RESULT
)
if (NOT ASN1C_RESULT EQUAL 0)
    message(FATAL_ERROR "asn1c failed: ${ASN1C_RESULT}")
endif()

file(GLOB GENERATED_FILES "${GENERATED_DIR}/*.c")
# Exclude the sample converter, it has its own main()
list(FILTER GENERATED_FILES EXCLUDE REGEX "/converter-[a-z]+\\.c$")
# Exclude OER support, asn1c 0.9.29 does not generate all the files it requires
list(FILTER GENERATED_FILES EXCLUDE REGEX "/(oer_[a-z]+|[A-Za-z_]+_oer)\\.c$")

add_executable(${PROJECT_NAME} test_package.c ${GENERATED_FILES})
target_include_directories(${PROJECT_NAME} PRIVATE "${GENERATED_DIR}")
target_compile_definitions(${PROJECT_NAME} PRIVATE ASN_DISABLE_OER_SUPPORT)
