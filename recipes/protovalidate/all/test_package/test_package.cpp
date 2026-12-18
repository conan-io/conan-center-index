#include <iostream>

#include "buf/validate/validate.pb.h"
#include "buf/validate/validator.h"
#include "google/protobuf/arena.h"

int main() {
    auto factory = buf::validate::ValidatorFactory::New();
    if (!factory.ok()) {
        std::cerr << factory.status() << std::endl;
        return 1;
    }
    google::protobuf::Arena arena;
    auto validator = (*factory)->NewValidator(&arena);
    buf::validate::FieldRules message;
    auto result = validator.Validate(message);
    if (!result.ok() || !result->success()) {
        std::cerr << "validation failed" << std::endl;
        return 1;
    }
    std::cout << "Validation succeeded" << std::endl;
    return 0;
}
