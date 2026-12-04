with source as (
    select * from {{ source('raw', 'DR2TOT_G') }}
),

renamed as (
    select
        cast(seqn as integer) as respondent_id,

        dr2tkcal as kcal,
        dr2tprot as protein,
        dr2tcarb as carbs,
        dr2ttfat as fat,
        dr2tsugr as sugar,
        dr2tfibe as fiber,
        dr2tsfat as fat_saturated,
        dr2tmfat as fat_monounsaturated,
        dr2tpfat as fat_polyunsaturated,
        dr2tp182 as omega6,
        dr2tp205 as omega3_epa,
        dr2tp226 as omega3_dha,
        dr2tchol as cholesterol,
        dr2tatoc as vitamin_e,
        dr2tret as retinol,
        dr2tvara as vitamin_a,
        dr2tacar as alpha_carotene,
        dr2tbcar as beta_carotene,
        dr2tcryp as beta_cryptoxanthin,
        dr2tlyco as lycopene,
        dr2tlz as lutein_zeaxanthin,
        dr2tvb1 as vitamin_b1,
        dr2tvb2 as vitamin_b2,
        dr2tniac as vitamin_b3,
        dr2tvb6 as vitamin_b6,
        dr2tfdfe as folate_dfe,
        dr2tchl as choline,
        dr2tvb12 as vitamin_b12,
        dr2tvc as vitamin_c,
        dr2tvd as vitamin_d,
        dr2tvk as vitamin_k,
        dr2tcalc as calcium,
        dr2tphos as phosphorus,
        dr2tmagn as magnesium,
        dr2tiron as iron,
        dr2tzinc as zinc,
        dr2tcopp as copper,
        dr2tsodi as sodium,
        dr2tpota as potassium,
        dr2tcaff as caffeine,
        dr2tsele as selenium,
        dr2ttheo as theobromine,
        dr2talco as alcohol,
        dr2_320z as water,

        coalesce(dr2drstz = 1, false) as has_reliable_data

    from source
)

select * from renamed
