from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.env import VirtualBuildEnv
from conan.tools.files import copy, get, rmdir
from conan.tools.microsoft import is_msvc
import os

required_conan_version = ">=2.1"


class CelCppConan(ConanFile):
    name = "cel-cpp"
    description = "C++ implementations of the Common Expression Language (CEL)"
    license = "Apache-2.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/cel-expr/cel-cpp"
    topics = ("cel", "common-expression-language", "expression", "policy", "protobuf")
    package_type = "static-library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "fPIC": [True, False],
    }
    default_options = {
        "fPIC": True,
    }

    def export_sources(self):
        copy(self, "CMakeLists.txt", self.recipe_folder, os.path.join(self.export_sources_folder, "src"))
        copy(self, "cel-cpp-CMakeLists.txt", self.recipe_folder, os.path.join(self.export_sources_folder, "src"))

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("abseil/20260526.0", transitive_headers=True, transitive_libs=True, force=True)
        self.requires("protobuf/7.35.1", transitive_headers=True, transitive_libs=True)
        self.requires("re2/20251105", transitive_headers=True, transitive_libs=True)

    def validate(self):
        check_min_cppstd(self, 17)
        if self.settings.compiler == "gcc" and self.settings.compiler.version < "9":
            raise ConanInvalidConfiguration(f"{self.ref} requires GCC >= 9")
        if self.settings.compiler == "clang" and self.settings.compiler.version < "13":
            raise ConanInvalidConfiguration(f"{self.ref} requires Clang >= 13")
        if is_msvc(self) and self.settings.compiler.get_safe("cppstd") not in ("20", "23", "gnu20", "gnu23"):
            raise ConanInvalidConfiguration(f"{self.ref} requires C++20 or newer when building with MSVC")

    def build_requirements(self):
        self.tool_requires("protobuf/<host_version>")
        self.tool_requires("antlr4/4.13.1")
        self.tool_requires("cmake/[>=3.16 <5]")

    def source(self):
        sources = self.conan_data["sources"][self.version]
        get(self, **sources["cel-cpp"], strip_root=True, destination="cel-cpp")
        get(self, **sources["cel-spec"], strip_root=True, destination="cel-spec")
        get(self, **sources["googleapis"], strip_root=True, destination="googleapis")
        get(self, **sources["antlr4"], strip_root=True, destination="antlr4")

    def generate(self):
        VirtualBuildEnv(self).generate()
        tc = CMakeToolchain(self)
        tc.variables["CMAKE_CXX_STANDARD"] = 20 if is_msvc(self) else 17
        protobuf_include_dir = self.dependencies["protobuf"].cpp_info.includedir
        tc.variables["PROTOBUF_IMPORT_PATH"] = protobuf_include_dir.replace("\\", "/")
        tc.generate()
        CMakeDeps(self).generate()

    def build(self):
        copy(self, "cel-cpp-CMakeLists.txt", self.source_folder, os.path.join(self.source_folder, "cel-cpp"))
        os.replace(os.path.join(self.source_folder, "cel-cpp", "cel-cpp-CMakeLists.txt"),
                   os.path.join(self.source_folder, "cel-cpp", "CMakeLists.txt"))
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", os.path.join(self.source_folder, "cel-cpp"), os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        include_dir = os.path.join(self.package_folder, "include", "cel-cpp")
        # Headers use include paths relative to the repository root
        copy(self, "*.h", os.path.join(self.source_folder, "cel-cpp"), include_dir)
        for gen_dir in ("proto_cc_googleapis", os.path.join("proto_cc_cel_spec", "proto")):
            copy(self, "*.pb.h", os.path.join(self.build_folder, "cel-cpp", "gen", gen_dir), include_dir)
        rmdir(self, os.path.join(include_dir, "bazel"))
        rmdir(self, os.path.join(include_dir, "testutil"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "cel-cpp")
        self.cpp_info.set_property("cmake_target_name", "cel-cpp::cel-cpp")
        self.cpp_info.includedirs = [os.path.join("include", "cel-cpp")]
        self.cpp_info.libs = ["cel_cpp", "cel_cpp_parser", "cel_cpp_spec_proto", "cel_googleapis_proto", "antlr4_static"]
        self.cpp_info.defines = ["ANTLR4CPP_USING_ABSEIL"]
        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.system_libs = ["m", "pthread"]
