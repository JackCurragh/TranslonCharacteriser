include { MOD_GPNSTAR_PREP as GPNSTAR_PREP } from '../../modules/local/gpnstar_prep'

workflow WF_GPNSTAR_PREP {
    take: CH_INPUT, OUTDIR
    main:
        GPNSTAR_PREP(CH_INPUT, OUTDIR)
    emit:
        GPNSTAR_PREP.out
}
