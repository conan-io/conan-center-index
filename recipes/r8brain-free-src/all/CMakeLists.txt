cmake_minimum_required(VERSION 3.15)
project(r8brain-free-src LANGUAGES C CXX)

add_library(r8brain)

set(R8BRAIN_BUNDLED_FFT OFF)
if(EXISTS ${R8BRAIN_SRC_DIR}/fft)
  # Since 7.0 the library is header-only, except for the bundled PFFFT backends
  set(R8BRAIN_BUNDLED_FFT ON)
  if(R8BRAIN_WITH_PFFFT)
    target_sources(r8brain PRIVATE ${R8BRAIN_SRC_DIR}/fft/pffft.c)
  elseif(R8BRAIN_WITH_PFFFT_DOUBLE)
    target_sources(r8brain PRIVATE ${R8BRAIN_SRC_DIR}/fft/pffft_double.c)
    # NEON is opt-in since 7.0; this has an effect on 64-bit ARM only
    target_compile_definitions(r8brain PRIVATE PFFFT_ENABLE_NEON)
  endif()
  find_library(LIBM m)
  if(LIBM)
    target_link_libraries(r8brain PRIVATE m)
  endif()
else()
  target_sources(r8brain PRIVATE ${R8BRAIN_SRC_DIR}/r8bbase.cpp)
  if(R8BRAIN_WITH_PFFFT)
    target_compile_definitions(r8brain PUBLIC R8B_PFFFT)
    find_package(pffft REQUIRED CONFIG)
    target_link_libraries(r8brain pffft::pffft)
  endif()
  if(R8BRAIN_WITH_PFFFT_DOUBLE)
    target_compile_definitions(r8brain PUBLIC R8B_PFFFT_DOUBLE)
    target_sources(r8brain PRIVATE ${R8BRAIN_SRC_DIR}/pffft_double/pffft_double.c)
  endif()
endif()

set_target_properties(r8brain PROPERTIES
    WINDOWS_EXPORT_ALL_SYMBOLS ON
)

include(GNUInstallDirs)

install(
  TARGETS r8brain
  RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
)

file(GLOB PUBLIC_HEADERS ${R8BRAIN_SRC_DIR}/*.h ${R8BRAIN_SRC_DIR}/*.inc)
install(FILES ${PUBLIC_HEADERS} DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
if(R8BRAIN_BUNDLED_FFT)
  if(R8BRAIN_WITH_PFFFT)
    install(FILES ${R8BRAIN_SRC_DIR}/fft/pffft.h DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/fft)
  elseif(R8BRAIN_WITH_PFFFT_DOUBLE)
    install(FILES ${R8BRAIN_SRC_DIR}/fft/pffft_double.h DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/fft)
  endif()
elseif(R8BRAIN_WITH_PFFFT_DOUBLE)
  list(APPEND PFFFT_DOUBLE_HEADERS
    ${R8BRAIN_SRC_DIR}/pffft_double/pffft_double.h
  )
  install(FILES ${PFFFT_DOUBLE_HEADERS} DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/pffft_double)

  list(APPEND PFFFT_DOUBLE_SIMD_HEADERS
    ${R8BRAIN_SRC_DIR}/pffft_double/simd/pf_avx_double.h
    ${R8BRAIN_SRC_DIR}/pffft_double/simd/pf_double.h
    ${R8BRAIN_SRC_DIR}/pffft_double/simd/pf_neon_double.h
    ${R8BRAIN_SRC_DIR}/pffft_double/simd/pf_neon_double_from_avx.h
    ${R8BRAIN_SRC_DIR}/pffft_double/simd/pf_scalar_double.h
    ${R8BRAIN_SRC_DIR}/pffft_double/simd/pf_sse2_double.h
  )
  install(FILES ${PFFFT_DOUBLE_SIMD_HEADERS} DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/pffft_double/simd)
endif()
