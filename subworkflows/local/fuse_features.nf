include { MOD_FUSE_FEATURES as FUSE } from '../../modules/local/fuse_features'

workflow WF_FUSE_FEATURES {
    take: CH_LIST, OUTDIR
    main:
        CH_LIST
            .map{ tuple(it[0] as String, it[1]) }
            .collect()
            .map { lst -> lst.collect{ it[1] } } // just files list
            .set { CH_FILES }
        FUSE(CH_FILES, OUTDIR)
    emit:
        FUSE.out
}
