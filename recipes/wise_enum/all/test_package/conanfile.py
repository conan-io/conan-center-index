from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import CMake, cmake_layout
from conan.tools.files import save
import os


class TestPackageConan(ConanFile):
    settings = "os", "arch", "compiler", "build_type"
    generators = "CMakeToolchain", "CMakeDeps", "VirtualRunEnv"
    test_type = "explicit"

    def layout(self):
        cmake_layout(self)

    def requirements(self):
        self.requires(self.tested_reference_str)

    def build(self):
        limit = self.dependencies["wise_enum"].options.max_enums
        limit_test = ""
        if limit:
            # Compile an enum at the requested limit against the packaged headers.
            entries = ", ".join(f"value_{i}" for i in range(int(str(limit))))
            limit_test = os.path.join(self.build_folder, "test_limit.cpp")
            save(self, limit_test,
                 "#include <wise_enum.h>\n"
                 f"WISE_ENUM_CLASS(LargeEnum, {entries})\n"
                 f'static_assert(wise_enum::enumerators<LargeEnum>::size == {limit}, "Unexpected size");\n')
        cmake = CMake(self)
        cmake.configure(variables={"LIMIT_TEST_SOURCE": limit_test})
        cmake.build()

    def test(self):
        if can_run(self):
            bin_path = os.path.join(self.cpp.build.bindirs[0], "test_package")
            self.run(bin_path, env="conanrun")
