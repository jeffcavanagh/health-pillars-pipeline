with source as (
    select * from {{ source('raw', 'DEMO_G') }}
),

renamed as (
    select
        cast(seqn as integer) as respondent_id,

        cast(sddsrvyr as integer) as survey_year_code,
        case
            when sddsrvyr = 1 then '1999-2000'
            when sddsrvyr = 2 then '2001-2002'
            when sddsrvyr = 3 then '2003-2004'
            when sddsrvyr = 4 then '2005-2006'
            when sddsrvyr = 5 then '2007-2008'
            when sddsrvyr = 6 then '2009-2010'
            when sddsrvyr = 7 then '2011-2012'
            when sddsrvyr = 8 then '2013-2014'
            when sddsrvyr = 9 then '2015-2016'
            when sddsrvyr = 10 then '2017-2018'
        end as survey_year,

        cast(riagendr as integer) as sex_code,
        case
            when riagendr = 1 then 'Male'
            when riagendr = 2 then 'Female'
        end as sex,

        cast(ridageyr as integer) as age_years,
        coalesce(ridageyr = 80, false) as is_age_topcoded,

        cast(ridreth3 as integer) as race_ethnicity_code,
        case
            when ridreth3 = 1 then 'Mexican American'
            when ridreth3 = 2 then 'Other Hispanic'
            when ridreth3 = 3 then 'Non-Hispanic White'
            when ridreth3 = 4 then 'Non-Hispanic Black'
            when ridreth3 = 6 then 'Non-Hispanic Asian'
            when ridreth3 = 7 then 'Other Race - Including Multi-Racial'
        end as race_ethnicity,

        cast(indfmin2 as integer) as family_income_code,
        case
            when indfmin2 = 1 then '<$0 - $4,999>'
            when indfmin2 = 2 then '$5,000 - $9,999'
            when indfmin2 = 3 then '$10,000 - $14,999'
            when indfmin2 = 4 then '$15,000 - $19,999'
            when indfmin2 = 5 then '$20,000 - $24,999'
            when indfmin2 = 6 then '$25,000 - $34,999'
            when indfmin2 = 7 then '$35,000 - $44,999'
            when indfmin2 = 8 then '$45,000 - $54,999'
            when indfmin2 = 9 then '$55,000 - $64,999'
            when indfmin2 = 10 then '$65,000 - $74,999'
            when indfmin2 = 12 then '$20,000 and Over'
            when indfmin2 = 13 then 'Under $20,000'
            when indfmin2 = 14 then '$75,000 - $99,999'
            when indfmin2 = 15 then '$100,000 and Over'
            when indfmin2 = 77 then 'Refused'
            when indfmin2 = 99 then 'Unknown'
            else 'Missing'
        end as family_income,

        indfmpir as income_poverty_ratio,
        coalesce(indfmpir = 5, false) as is_income_ratio_topcoded,

        cast(dmdfmsiz as integer) as family_size,
        coalesce(dmdfmsiz = 7, false) as is_family_size_topcoded

    from source

)

select * from renamed
