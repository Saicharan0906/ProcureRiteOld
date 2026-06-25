-- module=PDSC template=pdsc_approved_suppliers method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

DECLARE
    v_count NUMBER;
BEGIN

    SELECT COUNT(*)
    INTO v_count
    FROM rite_pdsc_approved_suppliers
    WHERE ASL_ID = :ASL_ID;

    IF v_count > 0 THEN

        UPDATE rite_pdsc_approved_suppliers
        SET
            ITEM_NUMBER = :ITEM_NUMBER,
            VENDOR_NAME = :VENDOR_NAME,
            VENDOR_SITE_ID = :VENDOR_SITE_ID,
            VENDOR_NUMBER = :VENDOR_NUMBER,
            VENDOR_SITE_CODE = :VENDOR_SITE_CODE,
            CATEGORY_SEGMENT = :CATEGORY_SEGMENT,
            CATEGORY_DESCRIPTION = :CATEGORY_DESCRIPTION,
            ATTRIBUTE1 = :ATTRIBUTE1,
            ATTRIBUTE2 = :ATTRIBUTE2,
            ATTRIBUTE3 = :ATTRIBUTE3,
            ATTRIBUTE4 = :ATTRIBUTE4,
            ATTRIBUTE5 = :ATTRIBUTE5,
            ATTRIBUTE6 = :ATTRIBUTE6,
            ATTRIBUTE7 = :ATTRIBUTE7,
            ATTRIBUTE8 = :ATTRIBUTE8,
            ATTRIBUTE9 = :ATTRIBUTE9,
            ATTRIBUTE10 = :ATTRIBUTE10,
            ATTRIBUTE11 = :ATTRIBUTE11,
            ATTRIBUTE12 = :ATTRIBUTE12,
            ATTRIBUTE13 = :ATTRIBUTE13,
            ATTRIBUTE14 = :ATTRIBUTE14,
            ATTRIBUTE15 = :ATTRIBUTE15,
            LAST_UPDATE_DATE = :LAST_UPDATE_DATE,
            LAST_UPDATED_BY = :LAST_UPDATED_BY,
            LAST_UPDATE_LOGIN = :LAST_UPDATE_LOGIN
        WHERE
            ASL_ID = :ASL_ID;

    ELSE

        INSERT INTO rite_pdsc_approved_suppliers
        (
            ITEM_NUMBER,
            VENDOR_NAME,
            VENDOR_SITE_ID,
            VENDOR_NUMBER,
            VENDOR_SITE_CODE,
            ASL_ID,
            CATEGORY_SEGMENT,
            CATEGORY_DESCRIPTION,
            ATTRIBUTE1,
            ATTRIBUTE2,
            ATTRIBUTE3,
            ATTRIBUTE4,
            ATTRIBUTE5,
            ATTRIBUTE6,
            ATTRIBUTE7,
            ATTRIBUTE8,
            ATTRIBUTE9,
            ATTRIBUTE10,
            ATTRIBUTE11,
            ATTRIBUTE12,
            ATTRIBUTE13,
            ATTRIBUTE14,
            ATTRIBUTE15,
            CREATION_DATE,
            LAST_UPDATE_DATE,
            LAST_UPDATED_BY,
            CREATED_BY,
            LAST_UPDATE_LOGIN
        )
        VALUES
        (
            :ITEM_NUMBER,
            :VENDOR_NAME,
            :VENDOR_SITE_ID,
            :VENDOR_NUMBER,
            :VENDOR_SITE_CODE,
            :ASL_ID,
            :CATEGORY_SEGMENT,
            :CATEGORY_DESCRIPTION,
            :ATTRIBUTE1,
            :ATTRIBUTE2,
            :ATTRIBUTE3,
            :ATTRIBUTE4,
            :ATTRIBUTE5,
            :ATTRIBUTE6,
            :ATTRIBUTE7,
            :ATTRIBUTE8,
            :ATTRIBUTE9,
            :ATTRIBUTE10,
            :ATTRIBUTE11,
            :ATTRIBUTE12,
            :ATTRIBUTE13,
            :ATTRIBUTE14,
            :ATTRIBUTE15,
            :CREATION_DATE,
            :LAST_UPDATE_DATE,
            :LAST_UPDATED_BY,
            :CREATED_BY,
            :LAST_UPDATE_LOGIN
        );

    END IF;

END;
