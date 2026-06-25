-- module=PDSC template=PDSC_INV_SUBINVENTORIES method=POST source_type=plsql/block items_per_page=0
-- captured 20260625T101939Z

DECLARE
    v_count NUMBER;
BEGIN

    SELECT COUNT(*)
    INTO v_count
    FROM rite_pdsc_INV_SUBinventories
    WHERE ORGANIZATION_ID = :ORGANIZATION_ID
    AND SECONDARY_INVENTORY_NAME = :SECONDARY_INVENTORY_NAME
    AND DESCRIPTION =:DESCRIPTION;

    IF v_count > 0 THEN

        UPDATE rite_pdsc_INV_SUBinventories
        SET
            ORGANIZATION_ID = :ORGANIZATION_ID,
            SECONDARY_INVENTORY_NAME = :SECONDARY_INVENTORY_NAME,
            DESCRIPTION = :DESCRIPTION
        WHERE ORGANIZATION_ID = :ORGANIZATION_ID
            AND SECONDARY_INVENTORY_NAME = :SECONDARY_INVENTORY_NAME
            AND DESCRIPTION = :DESCRIPTION;
ELSE

INSERT INTO rite_pdsc_INV_SUBinventories
        (
            ORGANIZATION_ID,
            SECONDARY_INVENTORY_NAME,
            DESCRIPTION
        )
        VALUES
        (
            :ORGANIZATION_ID,
            :SECONDARY_INVENTORY_NAME,
            :DESCRIPTION
        );
        END IF;
END;
