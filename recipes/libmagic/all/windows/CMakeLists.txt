cmake_minimum_required(VERSION 3.15)
project(libmagic LANGUAGES C)

find_package(tre CONFIG REQUIRED)
find_package(dirent CONFIG REQUIRED)
set(src "${CMAKE_CURRENT_SOURCE_DIR}/../src/src")
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Generate the same public header as src/Makefile.am, including the native
# signed size type needed by magic_getmaxparam() in 5.48.
file(READ "${src}/magic.h.in" magic_header)
string(REPLACE "." "" numeric_version "${FILE_VERSION}")
string(REPLACE "X.YY" "${numeric_version}" magic_header "${magic_header}")
if(magic_header MATCHES "ssize_t")
    string(REPLACE "#include <sys/types.h>"
        "#include <sys/types.h>\n#ifdef _MSC_VER\n#include <BaseTsd.h>\ntypedef SSIZE_T ssize_t;\n#endif"
        magic_header "${magic_header}")
endif()
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/magic.h" "${magic_header}")
configure_file(config.h.in config.h @ONLY)

set(core apprentice.c apptype.c ascmagic.c buffer.c cdf.c cdf_time.c compress.c
    der.c encoding.c fsmagic.c funcs.c is_csv.c is_json.c is_simh.c is_tar.c
    magic.c print.c readcdf.c readelf.c softmagic.c)
# Upstream fallback implementations for functions absent from the UCRT.
list(APPEND core asprintf.c asctime_r.c ctime_r.c dprintf.c fmtcheck.c getline.c
    gmtime_r.c localtime_r.c pread.c strcasestr.c strlcat.c strlcpy.c vasprintf.c)
if(EXISTS "${src}/swap.c")
    list(APPEND core swap.c)
endif()
list(TRANSFORM core PREPEND "${src}/")
add_library(magic ${core})
set_target_properties(magic PROPERTIES WINDOWS_EXPORT_ALL_SYMBOLS ON)
if(NOT BUILD_SHARED_LIBS)
    # The spelling is defined by upstream.
    target_compile_definitions(magic PRIVATE BUILD_AS_WINDOWS_STATIC_LIBARAY)
endif()
target_link_libraries(magic PRIVATE tre::tre dirent::dirent shlwapi)

add_executable(file_cli "${src}/file.c" "${src}/seccomp.c" "${src}/getopt_long.c")
if(EXISTS "${src}/landlock.c")
    target_sources(file_cli PRIVATE "${src}/landlock.c")
endif()
set_target_properties(file_cli PROPERTIES OUTPUT_NAME file)
target_link_libraries(file_cli PRIVATE magic tre::tre)
foreach(target IN ITEMS magic file_cli)
    target_compile_definitions(${target} PRIVATE HAVE_CONFIG_H WIN32_LEAN_AND_MEAN
        _CRT_SECURE_NO_WARNINGS _CRT_NONSTDC_NO_WARNINGS)
    target_include_directories(${target} PRIVATE "${CMAKE_CURRENT_BINARY_DIR}"
        "${CMAKE_CURRENT_SOURCE_DIR}" "${src}")
endforeach()

install(TARGETS magic file_cli RUNTIME DESTINATION bin ARCHIVE DESTINATION lib)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/magic.h" DESTINATION include)
