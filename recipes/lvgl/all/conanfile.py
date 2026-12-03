from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
from conan.tools.apple import is_apple_os
from conan.errors import ConanInvalidConfiguration
import os


required_conan_version = ">=2.4"


class PackageLVGLConan(ConanFile):
    name = "lvgl"
    description = "LVGL is a free, full-featured embedded UI library for small MCUs and 3D-capable MPUs"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://lvgl.io/"
    topics = ("display", "gui", "embedded", "graphics", "touchscreen")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True}
    implements = ["auto_shared_fpic"]

    def layout(self):
        cmake_layout(self, src_folder="src")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def validate(self):
        if is_apple_os(self) and self.options.shared:
            raise ConanInvalidConfiguration("Can build as static library on Apple OS only. See https://github.com/lvgl/lvgl/issues/11099")
        elif self.settings.os == "Windows" and self.options.shared:
            raise ConanInvalidConfiguration("Shared builds are not supported on Windows. See https://github.com/lvgl/lvgl/issues/11107")

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["LV_FETCH_DEPENDENCIES"] = False
        tc.cache_variables["CONFIG_LV_BUILD_DEMOS"] = False
        tc.cache_variables["CONFIG_LV_BUILD_EXAMPLES"] = False
        tc.cache_variables["LV_CONF_SKIP"] = True
        # INFO: No lv_conf.h is used, so LVGL features are enabled only by the C macros below (the CMake variables above do not reach the compiler)
        tc.preprocessor_definitions["LV_CONF_SKIP"] = "1"
        tc.preprocessor_definitions["LV_CONF_INCLUDE_SIMPLE"] = "1"
        # INFO: Enable the bundled ThorVG. lv_conf_internal.h does not turn on dependencies, it fails if they are missing: VECTOR_GRAPHIC needs MATRIX, which needs FLOAT
        tc.preprocessor_definitions["LV_USE_FLOAT"] = "1"
        tc.preprocessor_definitions["LV_USE_MATRIX"] = "1"
        tc.preprocessor_definitions["LV_USE_VECTOR_GRAPHIC"] = "1"
        tc.preprocessor_definitions["LV_USE_THORVG"] = "1"
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENCE.txt", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "LICENSE.txt", os.path.join(self.source_folder, "src", "libs", "thorvg"), os.path.join(self.package_folder, "licenses"))
        copy(self, "COPYRIGHTS.md", self.source_folder, os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rmdir(self, os.path.join(self.package_folder, "lib", "pkgconfig"))

    def package_info(self):
        self.cpp_info.components["thorvg"].libs = ["lvgl_thorvg"]
        self.cpp_info.components["thorvg"].set_property("cmake_target_name", "lvgl::lvgl_thorvg")

        self.cpp_info.components["lvgl"].libs = ["lvgl"]
        self.cpp_info.components["lvgl"].defines = ["LV_CONF_SKIP", "LV_CONF_INCLUDE_SIMPLE", "LV_USE_FLOAT=1", "LV_USE_MATRIX=1", "LV_USE_VECTOR_GRAPHIC=1", "LV_USE_THORVG=1"]
        self.cpp_info.components["lvgl"].set_property("cmake_target_name", "lvgl::lvgl")
        self.cpp_info.components["lvgl"].requires = ["thorvg"]
        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.components["lvgl"].system_libs = ["m"]
