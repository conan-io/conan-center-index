#include <cstdlib>
#include <iostream>

#include <nlohmann/json.hpp>

#include <valijson/adapters/nlohmann_json_adapter.hpp>
#include <valijson/schema.hpp>
#include <valijson/schema_parser.hpp>
#include <valijson/validator.hpp>

int main()
{
    const nlohmann::json schema_document = {{"type", "string"}};
    const nlohmann::json valid_document = "valid";
    const nlohmann::json invalid_document = 42;

    valijson::Schema schema;
    valijson::SchemaParser parser;
    parser.populateSchema(valijson::adapters::NlohmannJsonAdapter(schema_document), schema);

    valijson::Validator validator;
    if (!validator.validate(schema, valijson::adapters::NlohmannJsonAdapter(valid_document), nullptr)) {
        std::cerr << "Valid document was rejected\n";
        return EXIT_FAILURE;
    }
    if (validator.validate(schema, valijson::adapters::NlohmannJsonAdapter(invalid_document), nullptr)) {
        std::cerr << "Invalid document was accepted\n";
        return EXIT_FAILURE;
    }

    std::cout << "Valijson test package: schema validation passed\n";
    return EXIT_SUCCESS;
}
