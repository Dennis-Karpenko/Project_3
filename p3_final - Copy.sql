
-- creates reference tables, cleans and loads the main Application table
create table Agency (
    agency_code int primary key,
    agency_name text not null,
    agency_abbr varchar(10) not null
);

create table LoanType (
    loan_type int primary key,
    loan_type_name text not null
);

create table PropertyType (
    property_type int primary key,
    property_type_name text not null
);

create table LoanPurpose (
    loan_purpose int primary key,
    loan_purpose_name text not null
);

create table OwnerOccupancy (
    owner_occupancy int primary key,
    owner_occupancy_name text not null
);

create table Preapproval (
    preapproval int primary key,
    preapproval_name text not null
);

create table ActionTaken (
    action_taken int primary key,
    action_taken_name text not null
);

create table MSA (
    msamd int primary key,
    msamd_name text
);

create table State (
    state_code int primary key,
    state_name text,
    state_abbr varchar(2)
);

create table County (
    county_code int primary key,
    county_name text
);

create table Ethnicity (
    ethnicity_code int primary key,
    ethnicity_name text not null
);

create table Sex (
    sex_code int primary key,
    sex_name text not null
);

create table Purchaser (
    purchaser_type int primary key,
    purchaser_type_name text not null
);

create table DenialReason (
    denial_reason_code int primary key,
    denial_reason_name text
);

create table HOEPAStatus (
    hoepa_status int primary key,
    hoepa_status_name text not null
);

create table LienStatus (
    lien_status int primary key,
    lien_status_name text not null
);

create table EditStatus (
    edit_status int primary key,
    edit_status_name text
);

create table Race (
    race_code int primary key,
    race_name text
);

insert into Agency (agency_code, agency_name, agency_abbr)
select distinct cast(nullif(Agency_Code, '') as int), agency_name, agency_abbr
from Preliminary
where Agency_Code is not null and Agency_Code <> '';

insert into LoanType (loan_type, loan_type_name)
select distinct cast(nullif(Loan_Type, '') as int), loan_type_name
from Preliminary
where Loan_Type is not null and Loan_Type <> '';

insert into PropertyType (property_type, property_type_name)
select distinct cast(nullif(Property_Type, '') as int), property_type_name
from Preliminary
where Property_Type is not null and Property_Type <> '';

insert into LoanPurpose (loan_purpose, loan_purpose_name)
select distinct cast(nullif(Loan_Purpose, '') as int), loan_purpose_name
from Preliminary
where Loan_Purpose is not null and Loan_Purpose <> '';

insert into OwnerOccupancy (owner_occupancy, owner_occupancy_name)
select distinct cast(nullif(Occupancy, '') as int), owner_occupancy_name
from Preliminary
where Occupancy is not null and Occupancy <> '';

insert into Preapproval (preapproval, preapproval_name)
select distinct cast(nullif(Preapproval, '') as int), preapproval_name
from Preliminary
where Preapproval is not null and Preapproval <> '';

insert into ActionTaken (action_taken, action_taken_name)
select distinct cast(nullif(Action_Type, '') as int), action_taken_name
from Preliminary
where Action_Type is not null and Action_Type <> '';

insert into MSA (msamd, msamd_name)
select distinct cast(nullif(MSA_MD, '') as int), msamd_name
from Preliminary
where MSA_MD is not null and MSA_MD <> '';

insert into State (state_code, state_name, state_abbr)
select distinct cast(nullif(State_Code, '') as int), state_name, state_abbr
from Preliminary
where State_Code is not null and State_Code <> '';

insert into County (county_code, county_name)
select distinct cast(nullif(County_Code, '') as int), county_name
from Preliminary
where County_Code is not null and County_Code <> ''
on conflict (county_code) do nothing;

insert into Ethnicity (ethnicity_code, ethnicity_name)
select distinct cast(nullif(Applicant_Ethnicity, '') as int), applicant_ethnicity_name
from Preliminary
where Applicant_Ethnicity is not null and Applicant_Ethnicity <> ''
union
select distinct cast(nullif(Co_Applicant_Ethnicity, '') as int), co_applicant_ethnicity_name
from Preliminary
where Co_Applicant_Ethnicity is not null and Co_Applicant_Ethnicity <> ''
order by 1;

insert into Sex (sex_code, sex_name)
select distinct cast(nullif(Applicant_Sex, '') as int), applicant_sex_name
from Preliminary
where Applicant_Sex is not null and Applicant_Sex <> ''
union
select distinct cast(nullif(Co_Applicant_Sex, '') as int), co_applicant_sex_name
from Preliminary
where Co_Applicant_Sex is not null and Co_Applicant_Sex <> ''
order by 1;

insert into Purchaser (purchaser_type, purchaser_type_name)
select distinct cast(nullif(Purchaser_Type, '') as int), purchaser_type_name
from Preliminary
where Purchaser_Type is not null and Purchaser_Type <> '';

insert into DenialReason (denial_reason_code, denial_reason_name)
select distinct cast(nullif(Denial_Reason_1, '') as int), denial_reason_name_1
from Preliminary
where Denial_Reason_1 is not null and Denial_Reason_1 <> ''
union
select distinct cast(nullif(Denial_Reason_2, '') as int), denial_reason_name_2
from Preliminary
where Denial_Reason_2 is not null and Denial_Reason_2 <> ''
union
select distinct cast(nullif(Denial_Reason_3, '') as int), denial_reason_name_3
from Preliminary
where Denial_Reason_3 is not null and Denial_Reason_3 <> ''
order by 1;

insert into HOEPAStatus (hoepa_status, hoepa_status_name)
select distinct cast(nullif(HOEPA_Status, '') as int), hoepa_status_name
from Preliminary
where HOEPA_Status is not null and HOEPA_Status <> '';

insert into LienStatus (lien_status, lien_status_name)
select distinct cast(nullif(Lien_Status, '') as int), lien_status_name
from Preliminary
where Lien_Status is not null and Lien_Status <> '';

insert into EditStatus (edit_status, edit_status_name)
select distinct cast(nullif(Edit_Status, '') as int), edit_status_name
from Preliminary
where Edit_Status is not null and Edit_Status <> '';

insert into Race (race_code, race_name)
select distinct cast(nullif(Applicant_Race_1, '') as int), applicant_race_name_1
from Preliminary
where Applicant_Race_1 is not null and Applicant_Race_1 <> ''
union
select distinct cast(nullif(Applicant_Race_2, '') as int), applicant_race_name_2
from Preliminary
where Applicant_Race_2 is not null and Applicant_Race_2 <> ''
union
select distinct cast(nullif(Applicant_Race_3, '') as int), applicant_race_name_3
from Preliminary
where Applicant_Race_3 is not null and Applicant_Race_3 <> ''
union
select distinct cast(nullif(Applicant_Race_4, '') as int), applicant_race_name_4
from Preliminary
where Applicant_Race_4 is not null and Applicant_Race_4 <> ''
union
select distinct cast(nullif(Applicant_Race_5, '') as int), applicant_race_name_5
from Preliminary
where Applicant_Race_5 is not null and Applicant_Race_5 <> ''
union
select distinct cast(nullif(Co_Applicant_Race_1, '') as int), co_applicant_race_name_1
from Preliminary
where Co_Applicant_Race_1 is not null and Co_Applicant_Race_1 <> ''
union
select distinct cast(nullif(Co_Applicant_Race_2, '') as int), co_applicant_race_name_2
from Preliminary
where Co_Applicant_Race_2 is not null and Co_Applicant_Race_2 <> ''
union
select distinct cast(nullif(Co_Applicant_Race_3, '') as int), co_applicant_race_name_3
from Preliminary
where Co_Applicant_Race_3 is not null and Co_Applicant_Race_3 <> ''
union
select distinct cast(nullif(Co_Applicant_Race_4, '') as int), co_applicant_race_name_4
from Preliminary
where Co_Applicant_Race_4 is not null and Co_Applicant_Race_4 <> ''
union
select distinct cast(nullif(Co_Applicant_Race_5, '') as int), co_applicant_race_name_5
from Preliminary
where Co_Applicant_Race_5 is not null and Co_Applicant_Race_5 <> ''
order by 1;

insert into Race (race_code, race_name)
values (8, 'No co-applicant')
on conflict (race_code) do nothing;

create table Location (
    location_id serial primary key,
    msamd int references MSA(msamd),
    state_code int references State(state_code),
    county_code int references County(county_code),
    census_tract_number varchar(7),
    population int,
    minority_population numeric,
    hud_median_family_income int,
    tract_to_msamd_income numeric,
    number_of_owner_occupied_units int,
    number_of_1_to_4_family_units int
);

-- normalizes the data 
\echo 'Cleaning and normalizing location columns into PreliminaryLocationFull...'
create temp table PreliminaryLocationFull as
select
    p.id,

    cast(nullif(p.MSA_MD, '') as int) as msamd,
    cast(nullif(p.State_Code, '') as int) as state_code,
    cast(nullif(p.County_Code, '') as int) as county_code,
    nullif(p.Census_Tract_Number, '') as census_tract_number,

    cast(nullif(p.population, '') as int) as population,
    cast(nullif(p.minority_population, '') as numeric) as minority_population,
    cast(nullif(p.hud_median_family_income, '') as int) as hud_median_family_income,
    cast(nullif(p.tract_to_msamd_income, '') as numeric) as tract_to_msamd_income,
    cast(nullif(p.number_of_owner_occupied_units, '') as int) as number_of_owner_occupied_units,
    cast(nullif(p.number_of_1_to_4_family_units, '') as int) as number_of_1_to_4_family_units
from Preliminary p;

create index idx_plf_id on PreliminaryLocationFull(id);

-- indexing for location, needed to speed up the join in the main Application insert later (this is the slowest part)
\echo 'Creating PreliminaryGeoKey with cleaned and coalesced geo key columns...'
create temp table PreliminaryGeoKey as
select
    id,
    coalesce(msamd, -1) as msamd_key,
    coalesce(state_code, -1) as state_code_key,
    coalesce(county_code, -1) as county_code_key,
    coalesce(census_tract_number, '__NULL__') as census_tract_number_key
from PreliminaryLocationFull;

create index idx_pgk_id on PreliminaryGeoKey(id);
create index idx_pgk_geo
on PreliminaryGeoKey (
    msamd_key,
    state_code_key,
    county_code_key,
    census_tract_number_key
);

analyze PreliminaryLocationFull;
analyze PreliminaryGeoKey;

-- Inserts each location row once, then joins to get location_id for each application.
\echo 'Inserting distinct Location rows from PreliminaryLocationFull...'
insert into Location (
    msamd,
    state_code,
    county_code,
    census_tract_number,
    population,
    minority_population,
    hud_median_family_income,
    tract_to_msamd_income,
    number_of_owner_occupied_units,
    number_of_1_to_4_family_units
)
select distinct
    msamd,
    state_code,
    county_code,
    census_tract_number,
    population,
    minority_population,
    hud_median_family_income,
    tract_to_msamd_income,
    number_of_owner_occupied_units,
    number_of_1_to_4_family_units
from PreliminaryLocationFull;

-- enforces one Location row per 4 column geographic key, treating nulls as equal
create unique index idx_location_geo_key
on Location (
    msamd,
    state_code,
    county_code,
    census_tract_number
) nulls not distinct;

-- builds a geographic key to location_id mapping for fast joins in the main Application insert
\echo 'Creating GeoKeyToLocation mapping table for fast joins...'
create temp table GeoKeyToLocation as
select
    coalesce(l.msamd, -1) as msamd_key,
    coalesce(l.state_code, -1) as state_code_key,
    coalesce(l.county_code, -1) as county_code_key,
    coalesce(l.census_tract_number, '__NULL__') as census_tract_number_key,
    l.location_id
from Location l;

create unique index idx_gktl_geo
on GeoKeyToLocation (
    msamd_key,
    state_code_key,
    county_code_key,
    census_tract_number_key
);

analyze Location;
analyze GeoKeyToLocation;

create table Application (
    application_id int primary key,
    as_of_year int not null,
    respondent_id varchar(10) not null,
    agency_code int not null references Agency(agency_code),
    loan_type int not null references LoanType(loan_type),
    property_type int not null references PropertyType(property_type),
    loan_purpose int not null references LoanPurpose(loan_purpose),
    owner_occupancy int not null references OwnerOccupancy(owner_occupancy),
    loan_amount_000s int,
    preapproval int not null references Preapproval(preapproval),
    action_taken int not null references ActionTaken(action_taken),
    applicant_ethnicity int not null references Ethnicity(ethnicity_code),
    co_applicant_ethnicity int references Ethnicity(ethnicity_code),
    applicant_sex int not null references Sex(sex_code),
    co_applicant_sex int references Sex(sex_code),
    applicant_income_000s int,
    purchaser_type int not null references Purchaser(purchaser_type),
    rate_spread numeric,
    hoepa_status int not null references HOEPAStatus(hoepa_status),
    lien_status int references LienStatus(lien_status),
    edit_status int references EditStatus(edit_status),
    sequence_number varchar(7),
    application_date_indicator int,
    location_id int not null references Location(location_id)
);

-- final insert into Application, joining to lookup tables for foreign keys and to GeoKeyToLocation for location_id
\echo 'Inserting Application rows by joining Preliminary with GeoKeyToLocation...'
insert into Application (
    application_id, as_of_year, respondent_id, agency_code, loan_type, property_type,
    loan_purpose, owner_occupancy, loan_amount_000s, preapproval, action_taken,
    applicant_ethnicity, co_applicant_ethnicity, applicant_sex, co_applicant_sex,
    applicant_income_000s, purchaser_type, rate_spread, hoepa_status, lien_status,
    edit_status, sequence_number, application_date_indicator, location_id
)
select
    p.id,
    cast(nullif(p.As_of_Year, '') as int),
    p.Respondent_ID,
    cast(nullif(p.Agency_Code, '') as int),
    cast(nullif(p.Loan_Type, '') as int),
    cast(nullif(p.Property_Type, '') as int),
    cast(nullif(p.Loan_Purpose, '') as int),
    cast(nullif(p.Occupancy, '') as int),
    cast(nullif(p.Loan_Amount, '') as int),
    cast(nullif(p.Preapproval, '') as int),
    cast(nullif(p.Action_Type, '') as int),
    cast(nullif(p.Applicant_Ethnicity, '') as int),
    cast(nullif(p.Co_Applicant_Ethnicity, '') as int),
    cast(nullif(p.Applicant_Sex, '') as int),
    cast(nullif(p.Co_Applicant_Sex, '') as int),
    cast(nullif(p.Applicant_Income, '') as int),
    cast(nullif(p.Purchaser_Type, '') as int),
    cast(nullif(p.rate_spread, '') as numeric),
    cast(nullif(p.HOEPA_Status, '') as int),
    cast(nullif(p.Lien_Status, '') as int),
    cast(nullif(p.Edit_Status, '') as int),
    p.sequence_number,
    cast(nullif(p.application_date_indicator, '') as int),
    g.location_id
from Preliminary p
join PreliminaryGeoKey pgk
  on pgk.id = p.id
join GeoKeyToLocation g
  on g.msamd_key = pgk.msamd_key
 and g.state_code_key = pgk.state_code_key
 and g.county_code_key = pgk.county_code_key
 and g.census_tract_number_key = pgk.census_tract_number_key;

create index idx_application_location_id on Application(location_id);
create index idx_application_agency_code on Application(agency_code);
create index idx_application_loan_type on Application(loan_type);
create index idx_application_property_type on Application(property_type);
create index idx_application_loan_purpose on Application(loan_purpose);
create index idx_application_owner_occupancy on Application(owner_occupancy);
create index idx_application_preapproval on Application(preapproval);
create index idx_application_action_taken on Application(action_taken);
create index idx_application_app_eth on Application(applicant_ethnicity);
create index idx_application_coapp_eth on Application(co_applicant_ethnicity);
create index idx_application_app_sex on Application(applicant_sex);
create index idx_application_coapp_sex on Application(co_applicant_sex);
create index idx_application_purchaser on Application(purchaser_type);
create index idx_application_hoepa on Application(hoepa_status);
create index idx_application_lien on Application(lien_status);
create index idx_application_edit on Application(edit_status);

create table ApplicationRace (
    application_id int references Application(application_id),
    race_code int references Race(race_code),
    race_number int,
    primary key (application_id, race_number)
);

insert into ApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Applicant_Race_1, '') as int), 1
from Preliminary p
where p.Applicant_Race_1 <> '';

insert into ApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Applicant_Race_2, '') as int), 2
from Preliminary p
where p.Applicant_Race_2 <> '';

insert into ApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Applicant_Race_3, '') as int), 3
from Preliminary p
where p.Applicant_Race_3 <> '';

insert into ApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Applicant_Race_4, '') as int), 4
from Preliminary p
where p.Applicant_Race_4 <> '';

insert into ApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Applicant_Race_5, '') as int), 5
from Preliminary p
where p.Applicant_Race_5 <> '';



create table CoApplicationRace (
    application_id int references Application(application_id),
    race_code int references Race(race_code),
    race_number int,
    primary key (application_id, race_number)
);

insert into CoApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Co_Applicant_Race_1, '') as int), 1
from Preliminary p
where p.Co_Applicant_Race_1 <> '';

insert into CoApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Co_Applicant_Race_2, '') as int), 2
from Preliminary p
where p.Co_Applicant_Race_2 <> '';

insert into CoApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Co_Applicant_Race_3, '') as int), 3
from Preliminary p
where p.Co_Applicant_Race_3 <> '';

insert into CoApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Co_Applicant_Race_4, '') as int), 4
from Preliminary p
where p.Co_Applicant_Race_4 <> '';

insert into CoApplicationRace (application_id, race_code, race_number)
select p.id, cast(nullif(p.Co_Applicant_Race_5, '') as int), 5
from Preliminary p
where p.Co_Applicant_Race_5 <> '';



create table ApplicationDenialReason (
    application_id int references Application(application_id),
    denial_reason_code int references DenialReason(denial_reason_code),
    denial_number int,
    primary key (application_id, denial_number)
);

insert into ApplicationDenialReason (application_id, denial_reason_code, denial_number)
select p.id, cast(nullif(p.Denial_Reason_1, '') as int), 1
from Preliminary p
where p.Denial_Reason_1 is not null
  and p.Denial_Reason_1 <> '';

insert into ApplicationDenialReason (application_id, denial_reason_code, denial_number)
select p.id, cast(nullif(p.Denial_Reason_2, '') as int), 2
from Preliminary p
where p.Denial_Reason_2 is not null
  and p.Denial_Reason_2 <> '';

insert into ApplicationDenialReason (application_id, denial_reason_code, denial_number)
select p.id, cast(nullif(p.Denial_Reason_3, '') as int), 3
from Preliminary p
where p.Denial_Reason_3 is not null
  and p.Denial_Reason_3 <> '';


