# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""UNO helpers shared by the mail merge checks (check-mail-merge-word.py, check-mail-merge-date-names.py):
connect to an office started with --accept, and read the field columns of a merged letter."""
import time


def connect(port, timeout=180):
    import uno
    local = uno.getComponentContext()
    deadline = time.time() + timeout
    time.sleep(6)
    while True:
        try:
            resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
            ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext")
            ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx).getComponents()
            return ctx
        except Exception:  # NoConnectException until soffice listens; a disposed bridge while it restarts
            if time.time() > deadline:
                raise
            time.sleep(2)


def columns(doc, tries=20):
    for _ in range(tries):  # {column: data source}; read again while the reconnect job replaces the fields
        found, enum = {}, doc.TextFields.createEnumeration()
        try:
            while enum.hasMoreElements():
                field = enum.nextElement()
                if field.supportsService("com.sun.star.text.TextField.Database"):
                    found[field.TextFieldMaster.DataColumnName] = field.TextFieldMaster.DataBaseName
            return found
        except Exception:  # noqa: BLE001 - UnknownPropertyException for a field being replaced
            time.sleep(0.5)
    return found
