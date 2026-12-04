with source as (
    select * from {{ source('raw', 'DS1TOT_G') }}
),

renamed as (
    select
        cast(seqn as integer) as respondent_id,

        ds1tkcal as kcal,
        ds1tprot as protein,
        ds1tcarb as carbs,
        ds1ttfat as fat,
        ds1tsugr as sugar,
        ds1tfibe as fiber,
        ds1tsfat as fat_saturated,
        ds1tmfat as fat_monounsaturated,
        ds1tpfat as fat_polyunsaturated,
        ds1tchol as cholesterol,
        ds1tlyco as lycopene,
        ds1tlz as lutein_zeaxanthin,
        ds1tvb1 as vitamin_b1,
        ds1tvb2 as vitamin_b2,
        ds1tniac as vitamin_b3,
        ds1tvb6 as vitamin_b6,
        ds1tfdfe as folate_dfe,
        ds1tchl as choline,
        ds1tvb12 as vitamin_b12,
        ds1tvc as vitamin_c,
        ds1tvd as vitamin_d,
        ds1tvk as vitamin_k,
        ds1tcalc as calcium,
        ds1tphos as phosphorus,
        ds1tmagn as magnesium,
        ds1tiron as iron,
        ds1tzinc as zinc,
        ds1tcopp as copper,
        ds1tsodi as sodium,
        ds1tpota as potassium,
        ds1tcaff as caffeine,
        ds1tsele as selenium,
        ds1tiodi as iodine

    from source
)

select * from renamed
