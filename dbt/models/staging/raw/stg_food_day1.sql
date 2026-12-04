with source as (
    select * from {{ source('raw', 'DR1TOT_G') }}
),

renamed as (
    select
        cast(seqn as integer) as respondent_id,

        dr1tkcal as kcal,
        dr1tprot as protein,
        dr1tcarb as carbs,
        dr1ttfat as fat,
        dr1tsugr as sugar,
        dr1tfibe as fiber,
        dr1tsfat as fat_saturated,
        dr1tmfat as fat_monounsaturated,
        dr1tpfat as fat_polyunsaturated,
        dr1tp182 as omega6,
        dr1tp205 as omega3_epa,
        dr1tp226 as omega3_dha,
        dr1tchol as cholesterol,
        dr1tatoc as vitamin_e,
        dr1tret as retinol,
        dr1tvara as vitamin_a,
        dr1tacar as alpha_carotene,
        dr1tbcar as beta_carotene,
        dr1tcryp as beta_cryptoxanthin,
        dr1tlyco as lycopene,
        dr1tlz as lutein_zeaxanthin,
        dr1tvb1 as vitamin_b1,
        dr1tvb2 as vitamin_b2,
        dr1tniac as vitamin_b3,
        dr1tvb6 as vitamin_b6,
        dr1tfdfe as folate_dfe,
        dr1tchl as choline,
        dr1tvb12 as vitamin_b12,
        dr1tvc as vitamin_c,
        dr1tvd as vitamin_d,
        dr1tvk as vitamin_k,
        dr1tcalc as calcium,
        dr1tphos as phosphorus,
        dr1tmagn as magnesium,
        dr1tiron as iron,
        dr1tzinc as zinc,
        dr1tcopp as copper,
        dr1tsodi as sodium,
        dr1tpota as potassium,
        dr1tcaff as caffeine,
        dr1tsele as selenium,
        dr1ttheo as theobromine,
        dr1talco as alcohol,
        dr1_320z as water,

        coalesce(dr1drstz = 1, false) as has_reliable_data

    from source
)

select * from renamed
