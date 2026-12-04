with source as (
    select * from {{ source('raw', 'DS2TOT_G') }}
),

renamed as (
    select
        cast(seqn as integer) as respondent_id,

        ds2tkcal as kcal,
        ds2tprot as protein,
        ds2tcarb as carbs,
        ds2ttfat as fat,
        ds2tsugr as sugar,
        ds2tfibe as fiber,
        ds2tsfat as fat_saturated,
        ds2tmfat as fat_monounsaturated,
        ds2tpfat as fat_polyunsaturated,
        ds2tchol as cholesterol,
        ds2tlyco as lycopene,
        ds2tlz as lutein_zeaxanthin,
        ds2tvb1 as vitamin_b1,
        ds2tvb2 as vitamin_b2,
        ds2tniac as vitamin_b3,
        ds2tvb6 as vitamin_b6,
        ds2tfdfe as folate_dfe,
        ds2tchl as choline,
        ds2tvb12 as vitamin_b12,
        ds2tvc as vitamin_c,
        ds2tvd as vitamin_d,
        ds2tvk as vitamin_k,
        ds2tcalc as calcium,
        ds2tphos as phosphorus,
        ds2tmagn as magnesium,
        ds2tiron as iron,
        ds2tzinc as zinc,
        ds2tcopp as copper,
        ds2tsodi as sodium,
        ds2tpota as potassium,
        ds2tcaff as caffeine,
        ds2tsele as selenium,
        ds2tiodi as iodine

    from source
)

select * from renamed
