include { MOD_BASELINES as BASELINES } from '../../modules/local/baselines'

workflow WF_BASELINES {
    take: CH_INPUT, OUTDIR
    main:
        BASELINES(CH_INPUT, OUTDIR)
    emit:
        BASELINES.out // emits: tuple('baselines', file(features))
}
