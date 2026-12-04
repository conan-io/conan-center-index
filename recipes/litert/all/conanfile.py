from pathlib import Path

from conan.errors import ConanException, ConanInvalidConfiguration
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.env import VirtualBuildEnv
from conan.tools.files import (
    get,
    copy,
    apply_conandata_patches,
    export_conandata_patches,
)
from conan.tools.scm import Git

from conan import ConanFile


class LiteRTConan(ConanFile):
    name = "litert"
    license = "Apache License 2.0"
    author = "Tyler Mayoff, tyler.mayoff@hingehealth.com"
    description = "LiteRT"
    homepage = "https://ai.google.dev/edge/litert/next/overview"
    settings = "os", "compiler", "build_type", "arch"
    options = {"shared": [True, False]}
    default_options = {"shared": False}

    @property
    def _linux(self) -> bool:
        return self.settings.os == "Linux"

    @property
    def _macos(self) -> bool:
        return self.settings.os == "Macos"

    @property
    def _android(self) -> bool:
        return self.settings.os == "Android"

    @property
    def _ios(self) -> bool:
        return self.settings.os == "iOS"

    @property
    def _apple(self) -> bool:
        return self._ios or self._macos

    @property
    def _build_targets(self) -> list[str]:
        """CMake targets to build. Must match what package() ships for the shared option."""
        # The static build only needs litert_c_api: CMake builds its whole link closure, and
        # package() copies those archives.
        main = "litert_runtime_c_api_shared_lib"
        return ["litert_cc_api", main]

    def layout(self) -> None:
        cmake_layout(self, src_folder="litert")

    def export_sources(self):
        export_conandata_patches(self)

    def source(self):
        get(
            self,
            **self.conan_data["sources"][self.version],
            destination=self.source_folder,
            strip_root=True,
        )
        apply_conandata_patches(self)

    def generate(self):
        tc = CMakeToolchain(self, generator="Ninja")

        # LiteRT ships its own Find<pkg>.cmake modules that clone sources from the internet. Config
        # mode first makes find_package(Eigen3) use Conan's Eigen instead of cloning gitlab.com.
        tc.cache_variables["CMAKE_FIND_PACKAGE_PREFER_CONFIG"] = True
        # LiteRT's eigen.cmake used to set this OFF as a side effect. Without it, gemmlowp builds a
        # `benchmark` executable that clashes with Google Benchmark's `benchmark` target.
        tc.cache_variables["BUILD_TESTING"] = False

        tc.cache_variables["LITERT_ENABLE_ALL_VENDORS"] = False

        if self._linux:
            tc.variables["CMAKE_POLICY_VERSION_MINIMUM"] = "3.5"
            # libLiteRt.so dlopen()s the GPU accelerator plugin by bare name, and glibc resolves
            # that against libLiteRt.so's own RUNPATH -- not the executable's. $ORIGIN lets it find
            # the plugin package() installs beside it. The .so is copied from the build tree, so the
            # build rpath has to be the final one.
            tc.variables["CMAKE_BUILD_WITH_INSTALL_RPATH"] = True
            tc.variables["CMAKE_INSTALL_RPATH"] = "$ORIGIN"

        if self._android:
            tc.cache_variables["CMAKE_SHARED_LINKER_FLAGS"] = (
                "-Wl,-z,max-page-size=16384"
            )

        # When cross-compiling, TFLite needs host flatc to generate headers.
        # Disable building flatc for the target — it's a host tool and its
        # install() fails on iOS (missing BUNDLE DESTINATION).
        if hasattr(self, "dependencies"):
            flatbuffers_dep = self.dependencies.build.get("flatbuffers")
            if flatbuffers_dep:
                flatc_dir_path = Path(flatbuffers_dep.package_folder) / "bin"
                tc.variables["TFLITE_HOST_TOOLS_DIR"] = str(flatc_dir_path)
                tc.variables["FLATBUFFERS_BUILD_FLATC"] = False

        tc.generate()

        env = VirtualBuildEnv(self)
        env.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def requirements(self):
        self.requires("abseil/20260526.0", transitive_headers=True)
        self.requires("eigen/5.0.1")

    def build_requirements(self):
        self.tool_requires("flatbuffers/25.9.23")

    def build(self):
        cmake = CMake(self)
        cmake.configure(build_script_folder="litert")
        cmake.build(target=self._build_targets)

    def package(self):
        pkg = Path(self.package_folder)
        src = Path(self.source_folder)
        bld = Path(self.build_folder)

        copy(self, "LICENSE", src=src, dst=pkg / "licenses")

        copy(
            self,
            "*.h",
            src=src / "litert",
            dst=pkg / "include" / "litert",
            keep_path=True,
            excludes=["*test*", "*benchmark*", "*example*", "*testdata*"],
        )

        # Generated build_config.h
        copy(self, "*.h", src=bld / "include", dst=pkg / "include", keep_path=True)

        lib_dst = pkg / "lib"

        # LiteRt runtime shared lib (C API implementation)
        copy(self, "libLiteRt.dylib", src=bld / "c", dst=lib_dst)
        copy(self, "libLiteRt.so", src=bld / "c", dst=lib_dst)

        # C++ and C API static libs (shared build only; the static build gets them from the glob above)
        copy(self, "liblitert_cc_api.a", src=bld / "cc", dst=lib_dst)
        copy(self, "liblitert_c_api.a", src=bld / "c", dst=lib_dst)

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "litert")
        self.cpp_info.set_property("cmake_target_name", "litert::litert")
        self.cpp_info.includedirs = ["include"]

        self.cpp_info.libs = [
            "litert_cc_api",
            "litert_c_api",
            "LiteRt",
        ]

        if self._apple:
            self.cpp_info.frameworks = ["Foundation", "Metal", "Accelerate"]
