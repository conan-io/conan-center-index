from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get
from conan.tools.microsoft import is_msvc
import os

required_conan_version = ">=2.1"


class ProtovalidateConan(ConanFile):
    name = "protovalidate"
    description = "Semantic validation library for Protobuf, with CEL support (C++ implementation)"
    license = "Apache-2.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://protovalidate.com/"
    topics = ("protobuf", "validation", "cel", "protovalidate")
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

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("cel-cpp/0.16.1", transitive_headers=True, transitive_libs=True)
        self.requires("abseil/20260526.0", transitive_headers=True, transitive_libs=True, force=True)
        self.requires("protobuf/7.35.1", transitive_headers=True, transitive_libs=True)
        self.requires("re2/20251105")

    def validate(self):
        check_min_cppstd(self, 17)
        if is_msvc(self) and self.settings.compiler.get_safe("cppstd") not in ("20", "23", "gnu20", "gnu23"):
            raise ConanInvalidConfiguration(f"{self.ref} requires C++20 or newer when building with MSVC")

    def build_requirements(self):
        self.tool_requires("protobuf/<host_version>")
        self.tool_requires("cmake/[>=3.16 <5]")

    def source(self):
        sources = self.conan_data["sources"][self.version]
        get(self, **sources["protovalidate-cc"], strip_root=True, destination="protovalidate-cc")
        get(self, **sources["protovalidate"], strip_root=True, destination="protovalidate")

    def generate(self):
        tc = CMakeToolchain(self)
        tc.variables["CMAKE_CXX_STANDARD"] = 20 if is_msvc(self) else 17
        protobuf_include_dir = self.dependencies["protobuf"].cpp_info.includedir
        tc.variables["PROTOBUF_IMPORT_PATH"] = protobuf_include_dir.replace("\\", "/")
        tc.generate()
        CMakeDeps(self).generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", os.path.join(self.source_folder, "protovalidate-cc"), os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "protovalidate")
        self.cpp_info.set_property("cmake_target_name", "protovalidate::protovalidate")
        self.cpp_info.libs = ["protovalidate_cc", "protovalidate_proto"]
        self.cpp_info.requires = ["cel-cpp::cel-cpp", "abseil::abseil", "protobuf::libprotobuf", "re2::re2"]
