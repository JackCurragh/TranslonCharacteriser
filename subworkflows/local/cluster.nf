include { MOD_CLUSTER as CLUSTER } from '../../modules/local/cluster'

workflow WF_CLUSTER {
    take: CH_FEATS, OUTDIR
    main:
        CLUSTER(CH_FEATS, OUTDIR)
    emit:
        CLUSTER.out
}
