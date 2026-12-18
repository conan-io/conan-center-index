cmake_minimum_required(VERSION 3.15)
project(cel-cpp-wrapper LANGUAGES CXX)

find_package(absl REQUIRED CONFIG)
find_package(Protobuf REQUIRED CONFIG)
find_package(re2 REQUIRED CONFIG)
find_package(Threads REQUIRED)

# Directory containing google/protobuf/*.proto
set(PROTOC_EXECUTABLE $<TARGET_FILE:protobuf::protoc>)

set(googleapis_SOURCE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/googleapis)
set(cel_spec_SOURCE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/cel-spec)
set(antlr4_SOURCE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/antlr4)

# cel-cpp requires a C++ runtime for ANTLR4 built with ANTLR4CPP_USING_ABSEIL,
# which is not what the antlr4-cppruntime package provides.
file(GLOB_RECURSE ANTLR4_SOURCES ${antlr4_SOURCE_DIR}/runtime/Cpp/runtime/src/*.cpp)
add_library(antlr4_static STATIC ${ANTLR4_SOURCES})
target_include_directories(antlr4_static PUBLIC ${antlr4_SOURCE_DIR}/runtime/Cpp/runtime/src)
target_compile_definitions(antlr4_static PUBLIC ANTLR4CPP_USING_ABSEIL ANTLR4CPP_STATIC)
target_link_libraries(antlr4_static PUBLIC absl::base absl::strings)

find_program(ANTLR4_EXECUTABLE NAMES antlr4 antlr4.bat REQUIRED)
function(Antlr4Generate output_variable grammar_file namespace output_dir)
    get_filename_component(grammar_name ${grammar_file} NAME_WE)
    set(ANTLR4_GENERATED_FILES
        ${output_dir}/${grammar_name}Lexer.cpp
        ${output_dir}/${grammar_name}Lexer.h
        ${output_dir}/${grammar_name}Parser.cpp
        ${output_dir}/${grammar_name}Parser.h
        ${output_dir}/${grammar_name}BaseVisitor.cpp
        ${output_dir}/${grammar_name}BaseVisitor.h
        ${output_dir}/${grammar_name}Visitor.cpp
        ${output_dir}/${grammar_name}Visitor.h
    )
    file(MAKE_DIRECTORY ${output_dir})
    add_custom_command(
        OUTPUT ${ANTLR4_GENERATED_FILES}
        COMMAND ${ANTLR4_EXECUTABLE}
            -Dlanguage=Cpp
            -no-listener
            -visitor
            -o ${output_dir}
            -package ${namespace}
            ${grammar_file}
        DEPENDS ${grammar_file}
        COMMENT "Generating ANTLR4 parser from ${grammar_file}"
        VERBATIM
    )
    set(${output_variable} ${ANTLR4_GENERATED_FILES} PARENT_SCOPE)
endfunction()

add_subdirectory(cel-cpp)

include(GNUInstallDirs)
install(TARGETS cel_cpp cel_cpp_parser cel_googleapis_proto cel_cpp_spec_proto antlr4_static
        ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
        LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
        RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
