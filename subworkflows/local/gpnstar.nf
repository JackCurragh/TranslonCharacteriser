include { MOD_GPNSTAR as GPNSTAR } from '../../modules/local/gpnstar'

workflow WF_GPNSTAR {
    take: CH_INPUT, OUTDIR
    main:
        GPNSTAR(CH_INPUT, OUTDIR)
    emit:
        GPNSTAR.out
}
