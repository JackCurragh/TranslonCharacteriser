include { MOD_KOZAK as KOZAK } from '../../modules/local/kozak'

workflow WF_KOZAK {
    take: CH_INPUT, OUTDIR
    main:
        KOZAK(CH_INPUT, OUTDIR)
    emit:
        KOZAK.out
}
