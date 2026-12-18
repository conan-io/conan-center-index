import os

from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import apply_conandata_patches, copy, export_conandata_patches, get
from conan.tools.microsoft import is_msvc, is_msvc_static_runtime

required_conan_version = ">=2.0.9"


class GodotCppConan(ConanFile):
    name = "godot-cpp"
    description = "C++ bindings for the Godot Engine's GDExtension API"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/godotengine/godot-cpp"
    topics = ("godot", "game-engine", "gdextension", "bindings")
    package_type = "static-library"
    settings = "os", "arch", "compiler", "build_type"

    options = {
        "fPIC": [True, False],
        "api_version": ["ANY"],
        "target": ["template_debug", "template_release", "editor"],
    }
    default_options = {
        "fPIC": True,
        "api_version": None,
        "target": "template_debug",
    }

    def export_sources(self):
        export_conandata_patches(self)

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC
        self.options.api_version = self.conan_data["api_versions"][self.version][-1]

    def layout(self):
        cmake_layout(self, src_folder="src")

    def validate(self):
        if self.settings.os not in ("Windows", "Linux", "Macos", "iOS", "Android", "Emscripten"):
            raise ConanInvalidConfiguration(f"Does not support {self.settings.os}")
        if self.settings.os == "Emscripten" and self.settings.arch != "wasm":
            raise ConanInvalidConfiguration("On Emscripten requires arch=wasm")
        supported_apis = self.conan_data["api_versions"][self.version]
        if str(self.options.api_version) not in supported_apis:
            raise ConanInvalidConfiguration(
                f"{self.ref} does not support api_version={self.options.api_version}. "
                f"Supported versions: {', '.join(supported_apis)}"
            )

        check_min_cppstd(self, 17)

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)
        apply_conandata_patches(self)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["GODOTCPP_API_VERSION"] = str(self.options.api_version)
        tc.cache_variables["GODOTCPP_TARGET"] = self.options.target
        if is_msvc(self):
            tc.cache_variables["GODOTCPP_USE_STATIC_CPP"] = is_msvc_static_runtime(self)
        tc.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE.md", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "*", os.path.join(self.source_folder, "include"),
             os.path.join(self.package_folder, "include"))
        copy(self, "*", os.path.join(self.build_folder, "gen", "include"),
             os.path.join(self.package_folder, "include"))

        lib_folder = os.path.join(self.package_folder, "lib")
        copy(self, "*.a", os.path.join(self.build_folder, "bin"), lib_folder, keep_path=False)
        copy(self, "*.lib", os.path.join(self.build_folder, "bin"), lib_folder, keep_path=False)

    def package_info(self):
        self.cpp_info.libs = ["godot-cpp"]

        defines = ["GDEXTENSION", "THREADS_ENABLED"]

        if self.settings.os == "Windows":
            defines.append("WINDOWS_ENABLED")
        elif self.settings.os == "Linux":
            defines.extend(["LINUX_ENABLED", "UNIX_ENABLED"])
        elif self.settings.os == "Android":
            defines.extend(["ANDROID_ENABLED", "UNIX_ENABLED"])
        elif self.settings.os == "iOS":
            defines.extend(["IOS_ENABLED", "UNIX_ENABLED"])
        elif self.settings.os == "Emscripten":
            defines.extend(["WEB_ENABLED", "UNIX_ENABLED"])
        elif self.settings.os == "Macos":
            defines.extend(["MACOS_ENABLED", "UNIX_ENABLED"])

        if is_msvc(self):
            defines.extend(["TYPED_METHOD_BIND", "NOMINMAX", "_HAS_EXCEPTIONS=0"])
            self.cpp_info.cxxflags = ["/Zc:__cplusplus", "/utf-8"]

        if self.options.target != "template_release":
            defines.append("DEBUG_ENABLED")

        self.cpp_info.defines = defines

        if self.settings.os == "Emscripten":
            # Recreates the flags of upstream cmake/web.cmake so consumer GDExtensions link
            # as wasm side modules. -shared is left out of exelinkflags, it would turn an
            # executable linking godot-cpp into a side module that cannot be run.
            self.cpp_info.cxxflags = ["-sSIDE_MODULE=1", "-sSUPPORT_LONGJMP=wasm", "-sUSE_PTHREADS=1"]
            web_linkflags = ["-sWASM_BIGINT", "-sSUPPORT_LONGJMP=wasm", "-sUSE_PTHREADS=1",
                             "-fvisibility=hidden"]
            self.cpp_info.sharedlinkflags = web_linkflags + ["-shared"]
            self.cpp_info.exelinkflags = web_linkflags

        self.cpp_info.set_property("cmake_target_name", "godot-cpp")
        self.cpp_info.set_property("cmake_target_aliases", ["godot::cpp"])
