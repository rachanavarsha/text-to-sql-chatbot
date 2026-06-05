MERGE INTO `prj-ot-dev-bqsandbox-000001.hub.branches` AS hub
USING `prj-ot-dev-bqsandbox-000001.core.branches` AS core
ON hub.BranchId = core.BranchId
WHEN MATCHED THEN
    UPDATE SET
        hub.Name = core.Name,
        hub.Active = core.Active,
        hub.Color = core.Color,
        hub.Types = core.Types,
        hub.FacilityIds = core.FacilityIds,
        hub.DefaultFacility = core.DefaultFacility,
        hub.Market = core.Market,
        hub.Region = core.Region,
        hub.HRCode = core.HRCode,
        hub.TimeZone = core.TimeZone,
        hub.StreetAddress = core.StreetAddress,
        hub.Address2 = core.Address2,
        hub.City = core.City,
        hub.State = core.State,
        hub.Country = core.Country,
        hub.PostalCode = core.PostalCode,
        hub.Latitude = core.Latitude,
        hub.Longitude = core.Longitude,
        hub.Fax = core.Fax,
        hub.Email = core.Email,
        hub.Phone = core.Phone,
        hub.PublicPhone = core.PublicPhone,
        hub.InvoiceEmail = core.InvoiceEmail,
        hub.InvoicePhone = core.InvoicePhone,
        hub.InvoicePhoneExtension = core.InvoicePhoneExtension,
        hub.InvoicePhone2 = core.InvoicePhone2,
        hub.InvoicePhone2Extension = core.InvoicePhone2Extension,
        hub.IsActive = TRUE
WHEN NOT MATCHED THEN
    INSERT (BranchId, Name, Active, Color, Types, FacilityIds, DefaultFacility, Market, Region, HRCode, TimeZone, StreetAddress, Address2, City, State, Country, PostalCode, Latitude, Longitude, Fax, Email, Phone, PublicPhone, InvoiceEmail, InvoicePhone, InvoicePhoneExtension, InvoicePhone2, InvoicePhone2Extension, IsActive)
    VALUES (core.BranchId, core.Name, core.Active, core.Color, core.Types, core.FacilityIds, core.DefaultFacility, core.Market, core.Region, core.HRCode, core.TimeZone, core.StreetAddress, core.Address2, core.City, core.State, core.Country, core.PostalCode, core.Latitude, core.Longitude, core.Fax, core.Email, core.Phone, core.PublicPhone, core.InvoiceEmail, core.InvoicePhone, core.InvoicePhoneExtension, core.InvoicePhone2, core.InvoicePhone2Extension, TRUE);
 
 
UPDATE `prj-ot-dev-bqsandbox-000001.hub.branches`
SET IsActive = FALSE
WHERE BranchId NOT IN (SELECT BranchId FROM `prj-ot-dev-bqsandbox-000001.core.branches`);