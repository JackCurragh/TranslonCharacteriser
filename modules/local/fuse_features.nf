process MOD_FUSE_FEATURES {
    tag "fuse"
    publishDir { params.publish_by_step ? "$params.outdir/fused" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    path(FILES)
    val OUTDIR

    output:
    tuple val('fused'), path('features.tsv') into OUT

    script:
    """
    python3 \ 
      $projectDir/bin/fuse_features.py \
      --features ${FILES.join(' ')} \
      --output features.tsv
    """
}
