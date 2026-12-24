from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.microsoft import is_msvc
from conan.tools.files import get, copy
from conan.tools.scm import Version
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
import os

required_conan_version = ">=1.53.0"

class R8brainFreeSrcConan(ConanFile):
    name = "r8brain-free-src"
    description = "High-quality pro audio sample rate converter / resampler C++ library"
    license = "MIT"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/avaneev/r8brain-free-src"
    topics = ("audio", "sample-rate", "conversion", "audio-processing", "resampler")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
        "fft": ["ooura", "pffft", "pffft_double", ]
    }
    default_options = {
        "shared": False,
        "fPIC": True,
        "fft": "ooura",
    }
    exports_sources = ["CMakeLists.txt"]

    @property
    def _is_header_only(self):
        # Since 7.0 only the PFFFT backends have source files to compile
        return Version(self.version) >= "7.0" and self.options.fft == "ooura"

    def config_options(self):
        if self.settings.os == "Windows":
            del self.options.fPIC

    def configure(self):
        if self._is_header_only:
            self.package_type = "header-library"
            self.options.rm_safe("shared")
            self.options.rm_safe("fPIC")
        elif self.options.shared:
            self.options.rm_safe("fPIC")

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        # Since 7.0 the bundled pffft is used: pffft_zconvolve() is an r8brain addition that
        # relies on pffft's private internals, so it can't be built against the pffft package
        if self.options.fft == "pffft" and Version(self.version) < "7.0":
            self.requires("pffft/cci.20210511")
        # TODO: use pffft_double package when possible

    def package_id(self):
        # self.options is not accessible in package_id()
        if Version(self.version) >= "7.0" and self.info.options.fft == "ooura":
            self.info.clear()

    def validate(self):
        if self.options.fft == "ooura" and is_msvc(self) and self.options.get_safe("shared"):
            raise ConanInvalidConfiguration(f"{self.ref} cannot be built shared with Visual Studio")

        if self.options.fft == "pffft_double" and Version(self.version) < "4.10":
            raise ConanInvalidConfiguration(f"{self.ref} doesn't support pffft_double")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        if self._is_header_only:
            return

        tc = CMakeToolchain(self)
        tc.variables["R8BRAIN_SRC_DIR"] = self.source_folder.replace("\\", "/")
        tc.variables["R8BRAIN_WITH_PFFFT"] = self.options.fft == "pffft"
        tc.variables["R8BRAIN_WITH_PFFFT_DOUBLE"] = self.options.fft == "pffft_double"
        tc.generate()

        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        if self._is_header_only:
            return

        cmake = CMake(self)
        cmake.configure(build_script_folder=os.path.join(self.source_folder, os.pardir))
        cmake.build()

    def package(self):
        copy(self, pattern="LICENSE", dst=os.path.join(self.package_folder, "licenses"), src=self.source_folder)
        if self._is_header_only:
            include_folder = os.path.join(self.package_folder, "include")
            copy(self, "CDSP*", src=self.source_folder, dst=include_folder)
            copy(self, "r8b*.h", src=self.source_folder, dst=include_folder)
            copy(self, "fft4g.h", src=os.path.join(self.source_folder, "fft"), dst=os.path.join(include_folder, "fft"))
        else:
            cmake = CMake(self)
            cmake.install()

    def package_info(self):
        if self._is_header_only:
            self.cpp_info.bindirs = []
            self.cpp_info.libdirs = []
        else:
            self.cpp_info.libs = ["r8brain"]

        if self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.system_libs.extend(["pthread", "m",])

        if self.options.fft == "pffft":
            self.cpp_info.defines.append("R8B_PFFFT")
        if self.options.fft == "pffft_double":
            self.cpp_info.defines.append("R8B_PFFFT_DOUBLE")
