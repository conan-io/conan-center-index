#include <QCoreApplication>
#include <QQmlComponent>
#include <QQmlEngine>
#include <QQuickItem>

#include <iostream>
#include <memory>

int main(int argc, char *argv[])
{
    QCoreApplication app(argc, argv);
    QQmlEngine engine;
    QQmlComponent component(&engine, QUrl("qrc:/QtRecipeTest/TestQuick.qml"));
    std::unique_ptr<QObject> object(component.create());
    if (!object) {
        std::cerr << component.errorString().toStdString() << std::endl;
        return 1;
    }
    return qobject_cast<QQuickItem *>(object.get()) ? 0 : 1;
}
