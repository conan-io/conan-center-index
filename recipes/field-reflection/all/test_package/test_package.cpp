#include <field_reflection.hpp>

struct Item
{
    int id;
};

enum class Color
{
    red,
    green
};

int main()
{
    static_assert(field_reflection::field_name<Item, 0> == "id");
    static_assert(field_reflection::enum_name(Color::green) == "green");
    Item item{0};
    field_reflection::get_field<0>(item) = 7;
    return item.id == 7 ? 0 : 1;
}
