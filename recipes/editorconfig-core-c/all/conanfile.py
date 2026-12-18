import os
import re

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, load, replace_in_file, rm, rmdir, save

required_conan_version = ">=2.1"


class EditorConfigCoreCConan(ConanFile):
    name = "editorconfig-core-c"
    package_type = "library"
    description = "EditorConfig file parser written in C"
    license = "BSD-2-Clause", "BSD-3-Clause", "BSD-1-Clause", "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/editorconfig/editorconfig-core-c"
    topics = ("editorconfig", "parser", "configuration")
    settings = "os", "arch", "compiler", "build_type"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True}

    def config_options(self):
        if self.settings.os == "Windows":
            self.options.rm_safe("fPIC")

    def configure(self):
        if self.options.shared:
            self.options.rm_safe("fPIC")
        self.settings.rm_safe("compiler.cppstd")
        self.settings.rm_safe("compiler.libcxx")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("pcre2/10.49")

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.18.4 <4]")

    def validate(self):
        if not self.dependencies["pcre2"].options.build_pcre2_8:
            raise ConanInvalidConfiguration("EditorConfig requires the 8-bit PCRE2 library")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        cmakelists = os.path.join(self.source_folder, "src", "CMakeLists.txt")
        # The CLI forces a fully static link when building the static library.
        replace_in_file(self, cmakelists, "add_subdirectory(bin)", "")
        replace_in_file(self, cmakelists, "find_package(PCRE2 REQUIRED)",
                        "find_package(PCRE2 CONFIG REQUIRED)\nset(PCRE2_LIBRARIES PCRE2::8BIT)")

    def generate(self):
        CMakeDeps(self).generate()
        tc = CMakeToolchain(self)
        tc.variables["BUILD_STATICALLY_LINKED_EXE"] = not self.options.shared
        tc.variables["BUILD_DOCUMENTATION"] = False
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        licenses = os.path.join(self.package_folder, "licenses")
        copy(self, "LICENSE", self.source_folder, licenses)
        for filename in ("ini.h", "utarray.h", "misc.c"):
            source = load(self, os.path.join(self.source_folder, "src", "lib", filename))
            blocks = re.findall(r"/\*.*?\*/", source, re.DOTALL)
            notices = [block for block in blocks if "Copyright" in block]
            save(self, os.path.join(licenses, f"LICENSE-{filename}.txt"), "\n".join(notices))
        CMake(self).install()
        libdir = os.path.join(self.package_folder, "lib")
        rmdir(self, os.path.join(libdir, "cmake"))
        rmdir(self, os.path.join(libdir, "pkgconfig"))
        if self.options.shared:
            rm(self, "*editorconfig_static.*", libdir)

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "EditorConfig")
        self.cpp_info.set_property("cmake_target_name", "EditorConfig::EditorConfig")
        self.cpp_info.set_property("pkg_config_name", "editorconfig")
        self.cpp_info.libs = ["editorconfig" if self.options.shared else "editorconfig_static"]
        self.cpp_info.requires = ["pcre2::pcre2-8"]
        if self.settings.os == "Windows" and not self.options.shared:
            self.cpp_info.system_libs = ["shlwapi"]
