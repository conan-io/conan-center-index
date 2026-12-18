#include "pdf_ua_inspector.h"
#include <stdio.h>
#include <string.h>

int main(void) {
    const char *sample =
        "%PDF-1.7\n"
        "1 0 obj << /Type /Catalog /MarkInfo << /Marked true >> "
        "/StructTreeRoot 2 0 R /Lang (en-US) "
        "/ViewerPreferences << /DisplayDocTitle true >> >> endobj\n"
        "<x:xmpmeta><pdfuaid:part>1</pdfuaid:part></x:xmpmeta>\n"
        "%%EOF\n";

    pdf_ua_audit_t report;
    if (!pdf_ua_inspect_buffer((const uint8_t *)sample, strlen(sample), &report)) {
        return 1;
    }
    if (!report.has_pdf_header || !report.has_marked_true || !report.has_pdfua_xmp) {
        return 2;
    }
    printf("pdf-ua-inspector Conan test_package OK\n");
    return 0;
}
